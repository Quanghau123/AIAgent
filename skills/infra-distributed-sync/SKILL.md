---
name: infra-distributed-sync
description: Nguyên lý đồng bộ dữ liệu đa cụm, Outbox batching, bài học chống lệch pha, retry và bảo toàn audit
---

# Infra Distributed Sync

Skill này hướng dẫn thiết kế và vận hành đồng bộ dữ liệu giữa các cụm phân tán (Cloud $\leftrightarrow$ On-Premise / Edge). Mục tiêu cốt lõi: **Bảo vệ toàn vẹn dữ liệu, chống bão đồng bộ, và giải quyết triệt để các cạm bẫy thực chiến khi mạng chập chờn hoặc chạy offline.**

---

## 1. Bài Học Thực Chiến & Cạm Bẫy Chí Mạng (Production Lessons)

Thực tế vận hành tại các sự kiện lớn (như TWOH26) chỉ ra hai cạm bẫy gây hỏng dữ liệu nghiêm trọng nhất nếu chỉ dùng Last-Writer-Wins (LWW) hoặc Ledger Replay ngây thơ:

### 1.1. Cạm bẫy LWW trên Bộ Đếm (Counters) $\rightarrow$ Âm kho & Bùa phép "Nạp khống"
- **Sai lầm**: Đưa các trường đếm (`TotalQuantity`, `Points`) vào payload đồng bộ dạng LWW hoặc cố tình replay ledger khi hai cụm cùng chạy offline.
- **Hậu quả thực tế**: Hai cụm cùng đổi cạn quà trên kệ $\rightarrow$ Khi kết nối lại, kho bị đổi vượt (over-redemption) và âm thực tế. Hệ thống buộc phải tự chế bản ghi `SystemReplenish` nạp khống ảo để phương trình toán học cân bằng.
- **Giải pháp chuẩn**: **Phân bổ hạn ngạch (Inventory Quota Partitioning)**. Cấp hạn mức độc lập cho từng cụm (`AssignedQuota`). Mỗi cụm chỉ trừ trong quota của mình, không bao giờ chia sẻ chung một bộ đếm khi mất mạng.

### 1.2. Cạm bẫy Gói tin đến lệch pha (Out-Of-Order Causal Ordering) $\rightarrow$ Thu hồi quà oan
- **Sai lầm**: Gói đổi quà (Redeem) đến trước gói tích điểm (Earn). Cụm nhận thấy điểm âm liền vội vàng kích hoạt thu hồi quà (`GiftRecallBySync`). Sau đó gói tích điểm mới tới thì quà đã bị thu hồi vô cớ, tạo ra tồn kho ma và điểm ảo.
- **Giải pháp chuẩn**: **Hàng đợi phụ thuộc nhân quả (Causal Dependency Staging)**:
  - Gói phụ thuộc phải đính kèm `PrecedingTransactionId` hoặc `RequiredVersion`.
  - Nếu bản ghi tiền đề chưa tồn tại ở DB nhận, **tuyệt đối không kích hoạt giải quyết xung đột hay thu hồi quà ngay**. Đẩy gói tin vào hàng đợi chờ (`sync_inbox_pending`) với trạng thái `WaitingDependency` và lên lịch retry sau.

---

## 2. Luật Chống Dội Ngược (Anti-Echo Law) & Tránh Vỡ Change Tracker

1. **Anti-Echo Law**:
   - Tầng tiếp nhận (Inbox Resolver) ghi dữ liệu trực tiếp qua Unit of Work (`IRepositoryWrapper`).
   - **Tuyệt đối không gọi qua Application Services nghiệp vụ thông thường**, vì Application Service sẽ tự động sinh tiếp Outbox packet ngược lại, tạo thành vòng lặp bão đồng bộ vô tận giữa các node.
2. **EF Core Identity Map Crash trên Replay**:
   - Khi nhận gói tin phát lại (replay), Identity Map của `DbContext` sẽ ném ngoại lệ ngay trong bộ nhớ trước khi câu lệnh SQL chạm tới Database Unique Constraint.
   - Luôn thực hiện kiểm tra tồn tại (`AnyAsync` hoặc lookup) trước khi mở Transaction và chèn bản ghi.

---

## 3. Bảo Toàn Immutable Audit Snapshot Giữa Các Cụm

Khi đồng bộ các giao dịch tài chính hoặc kho giữa các cụm độc lập:
- Không bao giờ tính toán lại số dư sau thao tác tại cụm nhận.
- Cụm nhận phải lưu đúng ảnh chụp trạng thái (`StockAfter`, `BalanceAfter`) từ cụm gốc.
- Đính kèm định danh cụm phát sinh (`OriginClusterId`) vào metadata lịch sử giao dịch.

```csharp
public class TransactionSyncPayload
{
    public Guid TransactionId { get; set; }
    public Guid EntityId { get; set; }
    public int QuantityChanged { get; set; }
    public int StockAfter { get; set; } // Giữ nguyên giá trị từ cụm gốc
    public string OriginClusterId { get; set; } = default!;
    public DateTime PerformedAt { get; set; }
}
```

---

## 4. Chuẩn Vận Chuyển Air-Gapped (Đồng Bộ Qua File / USB)

Khi hai cụm hoàn toàn không có internet và phải chuyển gói đồng bộ bằng file vật lý:

1. **Định dạng Streaming `.jsonl.gz`**:
   - **Dòng 1 (Header)**: Chứa metadata `{ "schemaVersion": 1, "originClusterId": "...", "targetClusterId": "..." }`.
   - **Dòng 2..n+1 (Envelopes)**: Mỗi dòng là đúng một JSON envelope thô (enum định dạng số nguyên).
   - **Dòng n+2 (Trailer)**: Chứa tổng số dòng, checksum và chữ ký `{ "messageCount": n, "checksum": "...", "signature": "..." }`.
2. **Quy tắc tính Checksum an toàn với jsonb**:
   - Băm SHA-256 trên **chuỗi byte UTF-8 của dải dòng envelope thô** (từ dòng 2 đến n+1), mỗi dòng kết thúc bằng `\n`.
   - **Tuyệt đối không parse lại `Body` jsonb để tính hash**, vì PostgreSQL/jsonb tự động sắp xếp lại thứ tự thuộc tính làm sai lệch mã băm.
3. **Xác thực bảo mật**:
   - Ký trailer bằng HMAC-SHA256 với secret của cụm phát.
   - Cụm nhận kiểm tra bằng `CryptographicOperations.FixedTimeEquals` để chống tấn công Timing Attack.
   - Nếu Checksum hoặc Signature sai: **Từ chối toàn bộ file ngay lập tức (HTTP 400)**, không ghi bất kỳ dòng nào vào cơ sở dữ liệu.

---

## 5. Outbox Batching Và Chống Bão Đồng Bộ (Outbox Explosion)

Khi một giao dịch tác động lên nhiều entity con, gom nhóm message Outbox trước khi gửi đi để tránh làm sập đầu nhận.

Nguyên tắc xử lý:
1. **Debounce / Deduplication:** Trong cửa sổ 500ms đến 1s, gom các message có cùng `(EntityType, EntityId)`.
2. **Bulk Transfer:** Gửi theo lô từ 50 đến 200 bản ghi trong một HTTP request hoặc message queue.
3. **Partition Key:** Gắn khóa phân vùng (ví dụ `EventId` hoặc `TenantId`) để đảm bảo tuần tự trong cùng một phân vùng.

---

## 6. Idempotent Consumer & Xử Lý Out-Of-Order

Mạng phân tán có thể chuyển phát tin nhắn trùng lặp hoặc sai thứ tự thời gian.

Cấu trúc kiểm tra tính bất biến:
```csharp
public async Task ProcessSyncMessageAsync(TransactionSyncPayload payload, CancellationToken ct)
{
    // 1. Kiểm tra đã xử lý qua bảng SyncHistory hoặc IdempotencyKey
    bool alreadyProcessed = await repository.ExistsAsync<SyncHistory>(
        x => x.OriginClusterId == payload.OriginClusterId && x.TransactionId == payload.TransactionId,
        ct);

    if (alreadyProcessed)
    {
        logger.LogInformation("Bỏ qua tin nhắn đồng bộ đã xử lý: {TxId}", payload.TransactionId);
        return;
    }

    await using var tx = await repository.BeginTransactionAsync(ct);
    
    // 2. Ghi nhận dữ liệu và SyncHistory trong cùng transaction
    await ApplySyncDataAsync(payload, ct);
    await repository.AddAsync(new SyncHistory
    {
        TransactionId = payload.TransactionId,
        OriginClusterId = payload.OriginClusterId,
        ProcessedAt = DateTime.UtcNow
    }, ct);

    await tx.CommitAsync(ct);
}
```

---

## 7. Cơ Chế Retry Khi Gặp Lỗi Đối Tác

Không đánh dấu thất bại vĩnh viễn với các lỗi tạm thời hoặc lỗi phụ thuộc dữ liệu (kể cả HTTP 400 từ đối tác).

Chiến lược retry:
- Lên lịch retry tự động với Exponential Backoff kèm Jitter.
- Lưu lại nguyên văn lỗi chi tiết (`LastError`) để theo dõi trên dashboard.
- Chuyển sang Dead-Letter Queue khi vượt quá ngưỡng số lần thử tối đa.

---

## 8. Đồng Bộ Dữ Liệu Theo Con Trỏ (Cursor-Based Resilient Sync State)

Học từ kiến trúc kéo dữ liệu định kỳ của `ops-service`:

### 8.1. Cấu Trúc Bảng Trạng Thái Con Trỏ (SyncState Entity)
- Bảng `RegistrationSyncState`: lưu `Cursor` (dạng `long` hoặc `timestamp`), `LastSyncedAt`, `LastSuccessAt`.
- Mỗi lần chạy, đọc con trỏ đã lưu, kéo từng lô `(Cursor, PageSize)` từ API đối tác hoặc DB nguồn.

### 8.2. Chốt An Toàn Chống Treo Worker & Chống Lặp Vô Hạn
1. **Kiểm tra tiến bộ con trỏ (Cursor Advance Check)**:
   - Nếu `NextCursorId <= State.Cursor`: Ngắt ngay lập tức, ghi lỗi `Con trỏ không tiến: NextCursor <= CurrentCursor`.
   - Ngăn chặn hoàn toàn lỗi đối tác trả `HasMore=true` mãi mãi khiến Hangfire worker chạy vô tận.
2. **Quy tắc tiến con trỏ khi có bản ghi lỗi (Forward Progress)**:
   - Các bản ghi lỗi nghiệp vụ được lưu vào `SyncErrors`. Con trỏ **vẫn được cập nhật tiến lên**.
   - Tránh việc 1 bản ghi lỗi dữ liệu khóa chặt cả luồng đồng bộ vĩnh viễn.
3. **Khống chế trần lô (MaxPagesPerRun Budget)**:
   - Giới hạn ví dụ `MaxPagesPerRun = 50`. Khi chạm trần, ghi nhận con trỏ và dừng nhẹ nhàng; lượt cron sau sẽ chạy tiếp.
4. **Khóa chống chạy chồng trên Interface**:
   - Gắn `[DisableConcurrentExecution(timeoutInSeconds: 0)]` trực tiếp trên Interface service mà Hangfire đăng ký để đảm bảo không có 2 worker cùng kéo trùng dữ liệu.

5. **Bảo Vệ Transaction Khi Ghi Outbox Hàng Loạt (Outbox Idempotency Pre-Check)**:
   - Trước khi chèn sự kiện vào bảng Outbox, kiểm tra và lọc bỏ các `idempotency_key` đã tồn tại.
   - Tránh việc 1 message trùng lặp kích hoạt Unique Constraint vi phạm (`23505`) làm rollback toàn bộ giao dịch chính:

```csharp
// ✅ ĐÚNG: Lọc bỏ các key đã tồn tại trước khi AddRange vào Outbox table
var existingKeys = await dbContext.OutboxMessages
    .Where(x => newMessages.Select(m => m.IdempotencyKey).Contains(x.IdempotencyKey))
    .Select(x => x.IdempotencyKey)
    .ToListAsync(ct);

var messagesToInsert = newMessages
    .Where(m => !existingKeys.Contains(m.IdempotencyKey))
    .ToList();

if (messagesToInsert.Any())
{
    dbContext.OutboxMessages.AddRange(messagesToInsert);
}
```

6. **Quy Tắc Dọn Dẹp Rollback Bằng Token Độc Lập**:
   - Khi client hủy HTTP request (`OperationCanceledException`), `ct` sẽ bị hủy (`IsCancellationRequested = true`).
   - Nếu truyền chính `ct` đã hủy vào `RollbackAsync(ct)`, DB Driver sẽ từ chối thực thi hoặc ném thêm lỗi, khiến giao dịch bị treo.
   - Bắt buộc dùng `CancellationToken.None` cho các tác vụ hoàn tác, rollback và dọn dẹp:

```csharp
// ✅ ĐÚNG: Dùng CancellationToken.None để rollback an toàn khi client ngắt kết nối
await using var tx = await dbContext.Database.BeginTransactionAsync(ct);
try
{
    await ProcessBatchWorkAsync(batch, ct);
    await tx.CommitAsync(ct);
}
catch (OperationCanceledException)
{
    // CancellationToken.None đảm bảo DB driver thực thi rollback thành công
    await tx.RollbackAsync(CancellationToken.None);
    logger.LogWarning("Request bị hủy bởi client, đã rollback an toàn.");
    throw;
}
catch (Exception ex)
{
    await tx.RollbackAsync(CancellationToken.None);
    logger.LogError(ex, "Lỗi xử lý lô, đã rollback giao dịch.");
    throw;
}
```

---

## 9. Đồng Bộ Tài Nguyên Độc Lập & Chống Bẫy Fan-Out (Asset Decoupled Sync)

Bài học từ sự cố đồng bộ Creative giữa hai hệ thống đặt chỗ và phát sóng:

### 9.1. Tách Rời Tuyệt Đối Asset Khỏi Kế Hoạch Thực Thi (Decouple Asset from Placement)
- **Cạm bẫy**: Gắn chặt việc đồng bộ Asset tĩnh (ảnh, video, văn bản) với từng thiết bị vật lý và lịch phát sóng ngay lúc duyệt. Hậu quả là bùng nổ bản ghi nhân chéo (Cartesian Fan-Out), gây xung đột khóa và làm vỡ logic đồng bộ.
- **Quy tắc chuẩn**:
  - Asset được đồng bộ độc lập với định danh duy nhất (`AssetId`, `MediaUrl`, `Checksum`).
  - Thiết bị chỉ tải Asset về máy khi có Lịch phát sóng (Schedule) cụ thể tham chiếu đến `AssetId` đó.

### 9.2. Nhất Quán Một Kênh Vận Chuyển (Single Transport Principle)
- Nếu dùng HTTP RPC đồng bộ: Phải có `Idempotency-Key` và bảng Inbox ở đầu nhận.
- Nếu dùng Event-Driven bất đồng bộ: Phát qua Message Broker và xử lý qua Idempotent Consumer.
- Tuyệt đối không gọi song song vừa HTTP vừa bắn MQTT/Event cho cùng một trạng thái.

---

## Done when:
- Dữ liệu đồng bộ giữa các cụm bảo tồn 100% snapshot gốc mà không làm sai lệch audit.
- Tầng tiếp nhận có cơ chế chống trùng lặp Idempotency và chạy an toàn trong transaction.
- Asset đồng bộ độc lập khỏi thiết bị, loại bỏ hoàn toàn bẫy nhân chéo Cartesian Fan-Out.
- Triệt tiêu hoàn toàn rủi ro bán vượt kho nhờ cơ chế hạn ngạch và loại bỏ bẫy thu hồi quà oan bằng hàng đợi phụ thuộc.
- File sync air-gapped tuân thủ stream `.jsonl.gz`, tính hash raw bytes và xác thực constant-time.

## Next step:
- Kiểm tra kịch bản mất kết nối mạng giữa hai cụm và phục hồi đồng bộ tự động.
