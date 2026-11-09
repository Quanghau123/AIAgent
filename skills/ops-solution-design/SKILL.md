---
name: ops-solution-design
description: >
  Cẩm nang thiết kế giải pháp và kiến trúc kỹ thuật: lựa chọn pattern (Outbox, Idempotency, Concurrency, Cache), ma trận đánh giá trade-off và chia nhỏ phase thực thi an toàn.
---

# Architecture & Solution Design Framework

Skill này cung cấp quy trình và các mẫu thiết kế giải pháp kỹ thuật chuẩn mực cho bài toán phân tán.
Nó tập trung vào tính toàn vẹn dữ liệu, hiệu năng cao và phân rã task an toàn trước khi lập trình.

---

## 1. Nguyên Tắc Thiết Kế Cốt Lõi

1. **Tuân thủ quy ước có sẵn**: Nếu dự án đã có convention ổn định (ví dụ đã dùng MediatR + EF Core), ưu tiên mở rộng theo convention đó. Không tự ý đẻ thêm công nghệ/thư viện mới nếu không có lý do kiến trúc bắt buộc.
2. **Không làm kiến trúc trên giấy**: Mọi quyết định thiết kế phải giải quyết được một rủi ro thực tế (Data inconsistency, Race condition, Network timeout, High latency).
3. **Phân rã thành các phase nhỏ có thể kiểm chứng độc lập**: Không dồn toàn bộ thay đổi lớn vào một lần sửa duy nhất.

---

## 2. Catalog 4 Mẫu Kiến Trúc Thực Chiến Cho .NET

### 2.1. Transactional Outbox Pattern (Giải Quyết Vấn Đề Dual-Write)
- **Bài toán**: Khi một thao tác vừa phải lưu dữ liệu vào Database, vừa phải gửi thông điệp ra Message Broker (RabbitMQ / Kafka / Redis Stream). Nếu DB lưu thành công nhưng gửi message thất bại, dữ liệu giữa 2 hệ thống bị lệch nhau.
- **Giải pháp Outbox**:
  1. Trong cùng một Local Database Transaction: Lưu Entity chính và chèn một bản ghi sự kiện vào bảng `OutboxMessages`.
  2. Một Background Worker riêng đọc các bản ghi từ bảng `OutboxMessages`, bắn vào Message Broker và đánh dấu `ProcessedAt = UtcNow`.
- **Mã nguồn thiết kế mẫu**:
```csharp
// Trong Transaction Scope
await using var tx = await _context.Database.BeginTransactionAsync(ct);

// 1. Lưu thay đổi nghiệp vụ
_context.Orders.Add(order);

// 2. Lưu sự kiện vào Outbox Table
_context.OutboxMessages.Add(new OutboxMessage
{
    Id = Guid.NewGuid(),
    Type = nameof(OrderCreatedEvent),
    Payload = JsonSerializer.Serialize(new OrderCreatedEvent(order.Id)),
    CreatedAt = DateTime.UtcNow
});

await _context.SaveChangesAsync(ct);
await tx.CommitAsync(ct);
```

---

### 2.2. Kiểm Soát Tranh Chấp: Optimistic Concurrency vs Distributed Lock
- **Khi nào chọn Optimistic Concurrency (Khóa Lạc Quan)**:
  - Khi tần suất tranh chấp thấp (người dùng thỉnh thoảng mới sửa cùng lúc).
  - Sử dụng cột `RowVersion` / `xmin` trong Postgres hoặc `[Timestamp]` trong SQL Server.
  - EF Core sẽ tự động ném `DbUpdateConcurrencyException` nếu dữ liệu đã bị sửa bởi request khác $\rightarrow$ Trả về mã HTTP `409 Conflict`.
- **Khi nào chọn Distributed Lock (Khóa Phân Tán qua Redis)**:
  - Khi tần suất tranh chấp cực cao (Flash sale, tranh vé xem phim, ví điện tử).
  - Phải có cơ chế Release lock trong khối `finally` và có TTL (Time-To-Live) chống deadlock khi node bị crash.
```csharp
// Mẫu sử dụng RedLock / Distributed Lock
var lockKey = $"lock:wallet:{userId}";
if (await _distributedLock.AcquireAsync(lockKey, expiry: TimeSpan.FromSeconds(5)))
{
    try {
        await DeductBalanceAsync(userId, amount, ct);
    } finally {
        await _distributedLock.ReleaseAsync(lockKey);
    }
}
```

---

### 2.3. Idempotency Key Pattern (Chống Trừ Tiền & Thao Tác Trùng Lặp)
- **Bài toán**: Client bấm nút thanh toán 2 lần do mạng lag, hoặc Payment Gateway tự động retry webhook $\rightarrow$ Người dùng bị trừ tiền 2 lần.
- **Giải pháp**:
  1. Yêu cầu Client gửi kèm header `X-Idempotency-Key` (hoặc lấy hash của OrderId + Action).
  2. Middleware hoặc Service kiểm tra:
     - Nếu Key chưa tồn tại: Lưu Key vào Redis/DB với trạng thái `Processing`.
     - Nếu Key đang `Processing`: Trả về `409 Conflict` (yêu cầu chờ).
     - Nếu Key đã `Completed`: Trả lại đúng Response đã lưu trước đó mà không thực thi lại logic trừ tiền.

---

### 2.4. Chiến Lược Cache-Aside & Chống Cache Stampede
- **Bài toán**: Khi 1 cache key quan trọng bị hết hạn (expired), hàng nghìn request đồng thời ập vào DB để query lại cùng một dữ liệu, làm sập Database.
- **Giải pháp**:
  - Dùng `SemaphoreSlim` (cho single-instance) hoặc Distributed Lock để chỉ cho phép **1 request duy nhất** được quyền truy vấn DB và tái tạo Cache; các request khác chờ nhận kết quả từ request đó.

---

## 3. Ma Trận Đánh Giá Đánh Đổi (Trade-Off Matrix)

Khi đưa ra phương án thiết kế cho người dùng, Agent cần lập bảng so sánh theo 4 tiêu chí:

| Phương án | Tính Nhất Quán (Consistency) | Độ Trễ (Latency) | Độ Phức Tạp Triển Khai | Rủi Ro Vận Hành |
|---|---|---|---|---|
| **A: Direct HTTP Call** | Kém (dễ lỗi khi downstream sập) | Thấp nhất | Rất đơn giản | Rủi ro cascade failure cao |
| **B: Transactional Outbox** | Rất cao (Đảm bảo At-least-once) | Trung bình (Bất đồng bộ) | Trung bình (Cần background worker) | Cần giám sát bảng Outbox |
| **C: Distributed Lock** | Tuyệt đối | Tăng nhẹ (chờ lock) | Cao (Cần Redis cluster) | Nguy cơ deadlock nếu quên TTL |

---

## 4. Chiến Lược Chia Nhỏ Task Thực Thi (Phased Task Breakdown)

Khi một giải pháp liên quan đến nhiều tầng, bắt buộc phải chia nhỏ theo trình tự an toàn sau:

```text
Phase 1: Database & Model (Schema, Migration note, Base Entity)
   └── Đảm bảo model dữ liệu toàn vẹn trước khi code logic.

Phase 2: Repository & Data Access (Query, Index, Projection)
   └── Đảm bảo query tối ưu và có AsNoTracking/ProjectTo.

Phase 3: Core Service & Business Invariants
   └── Viết nghiệp vụ cốt lõi kèm 3-4 bài Unit Test Invariant/Inversion.

Phase 4: API Endpoint & Contract Validation
   └── Xây dựng Controller, Request Validator, Response Wrapper.

Phase 5: Background Jobs / Integration & Cache
   └── Kết nối Outbox Worker, Distributed Lock, Cache Invalidation.
```

---

## 5. Mẫu Tài Liệu Thiết Kế (Solution Design Summary)

```text
======================= SOLUTION DESIGN SUMMARY =======================
1. Bài Toán Nghiệp Vụ:
   - Xử lý hoàn tiền cho đơn hàng hủy với bảo đảm không hoàn 2 lần.

2. Pattern Được Lựa Chọn:
   - Idempotency Key qua Redis (TTL 24h) + Transactional Outbox gửi Event sang ví tiền.

3. Lý Do Lựa Chọn & Trade-Off:
   - Chấp nhận tăng độ trễ 1-2 giây để đổi lấy bảo đảm 100% không hoàn tiền trùng lặp.
   - Chi phí hạ tầng tối thiểu vì tận dụng Redis và Postgres có sẵn của repo.

4. Kế Hoạch Triển Khai (Phases):
   - Phase 1: Tạo bảng OutboxMessage và cập nhật OrderStatus.
   - Phase 2: Viết RefundOrderService bảo vệ bất biến đơn hàng.
   - Phase 3: Viết 3 Unit Test (Invariant, Inversion, Idempotency).
   - Phase 4: Thêm Endpoint POST /api/orders/{id}/refund.
======================================================================
```

---

## Done when:
- Giải pháp kiến trúc giải quyết trọn vẹn rủi ro, có mã nguồn minh họa và ma trận trade-off rõ ràng.

## Next step:
- Chuyển sang `flow-task-breakdown`, `flow-plan-output` hoặc bắt tay vào implement sau khi người dùng duyệt phương án.
