---
description: Nguyên lý đồng bộ dữ liệu đa cụm, Outbox batching và bảo toàn audit snapshot
---

# Infra Distributed Sync

Skill này hướng dẫn thiết kế và vận hành đồng bộ dữ liệu giữa các cụm phân tán (Cloud $\leftrightarrow$ On-Premise / Edge).

## 1. Bảo Toàn Immutable Audit Snapshot Giữa Các Cụm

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

## 2. Outbox Batching Và Chống Bão Đồng Bộ (Outbox Explosion)

Khi một giao dịch tác động lên nhiều entity con, gom nhóm message Outbox trước khi gửi đi để tránh làm sập đầu nhận.

Nguyên tắc xử lý:
1. **Debounce / Deduplication:** Trong cửa sổ 500ms đến 1s, gom các message có cùng `(EntityType, EntityId)`.
2. **Bulk Transfer:** Gửi theo lô từ 50 đến 200 bản ghi trong một HTTP request hoặc message queue.
3. **Partition Key:** Gắn khóa phân vùng (ví dụ `EventId` hoặc `TenantId`) để đảm bảo tuần tự trong cùng một phân vùng.

---

## 3. Idempotent Consumer & Xử Lý Out-Of-Order

Mạng phân tán có thể chuyển phát tin nhắn trùng lặp hoặc sai thứ tự thời gian.

Cấu trúc kiểm tra tính bất biến:
```csharp
public async Task ProcessSyncMessageAsync(TransactionSyncPayload payload, CancellationToken ct)
{
    // Kiểm tra đã xử lý qua bảng SyncHistory hoặc IdempotencyKey
    bool alreadyProcessed = await repository.ExistsAsync<SyncHistory>(
        x => x.OriginClusterId == payload.OriginClusterId && x.TransactionId == payload.TransactionId,
        ct);

    if (alreadyProcessed)
    {
        logger.LogInformation("Bỏ qua tin nhắn đồng bộ đã xử lý: {TxId}", payload.TransactionId);
        return;
    }

    await using var tx = await repository.BeginTransactionAsync(ct);
    
    // Áp dụng dữ liệu và ghi nhận SyncHistory trong cùng transaction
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

## 4. Cơ Chế Retry Khi Gặp Lỗi Đối Tác

Không đánh dấu thất bại vĩnh viễn với các lỗi tạm thời hoặc lỗi phụ thuộc dữ liệu (kể cả HTTP 400 từ đối tác).

Chiến lược retry:
- Lên lịch retry tự động với Exponential Backoff kèm Jitter.
- Lưu lại nguyên văn lỗi chi tiết (`LastError`) để theo dõi trên dashboard.
- Chuyển sang Dead-Letter Queue khi vượt quá ngưỡng số lần thử tối đa.

---

## Done when:
- Dữ liệu đồng bộ giữa các cụm bảo tồn 100% snapshot gốc mà không làm sai lệch audit.
- Tầng tiếp nhận có cơ chế chống trùng lặp Idempotency và chạy an toàn trong transaction.

## Next step:
- Kiểm tra kịch bản mất kết nối mạng giữa hai cụm và phục hồi đồng bộ tự động.
