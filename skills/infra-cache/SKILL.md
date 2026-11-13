---
name: infra-cache
description: "Cẩm nang thiết kế bộ nhớ đệm (Caching): chiến lược Cache-Aside, phòng chống Cache Stampede bằng SemaphoreSlim, Jitter TTL và đồng bộ đa tầng."
---

# Production Caching Playbook

Skill này cung cấp các mô hình kiến trúc bộ nhớ đệm (Cache) tối ưu trong .NET/C#. Mục tiêu cốt lõi: **Giảm tải cho Database, tăng tốc độ phản hồi API, chống sập server do Cache Stampede và đảm bảo tính nhất quán dữ liệu.**

---

## 1. Nguyên Tắc Cốt Lõi

1. **Cache là lớp tối ưu, không phải Source of Truth**: Dữ liệu trong Cache có thể bị xóa bất cứ lúc nào mà hệ thống vẫn phải hoạt động bình thường.
2. **Không cache vô tội vạ**: Chỉ cache các dữ liệu có tần suất đọc nhiều, ghi ít (Read-Heavy, Write-Light) hoặc các phép tính toán tốn kém CPU/I/O.
3. **Luôn có thời gian sống (TTL)**: Mọi cache key bắt buộc phải có TTL để tránh tình trạng rò rỉ bộ nhớ hoặc dữ liệu cũ tồn tại vĩnh viễn.

---

## 2. Chiến Lược Cache-Aside Chuẩn (Kèm Jitter TTL)

Cache-Aside là mô hình tiêu chuẩn và an toàn nhất cho các ứng dụng web backend:
1. Kiểm tra Cache trước. Nếu trúng (Cache Hit), trả dữ liệu ngay.
2. Nếu trượt (Cache Miss), truy vấn từ Database.
3. Ghi kết quả vào Cache kèm **Jitter TTL** (thời gian sống có độ lệch ngẫu nhiên) rồi trả về cho client.

### Tại sao cần Jitter TTL?
Nếu 10,000 sản phẩm cùng được set TTL đúng 10 phút, sau 10 phút toàn bộ 10,000 key sẽ đồng loạt hết hạn tại cùng một giây. Hàng nghìn request tiếp theo sẽ dội thẳng vào Database, gây sập hệ thống (Thundering Herd).

```csharp
public static class CacheTtlHelper
{
    // Thêm độ lệch ngẫu nhiên từ 10% đến 20% vào TTL gốc
    public static TimeSpan WithJitter(TimeSpan baseTtl, int maxJitterSeconds = 30)
    {
        var jitter = Random.Shared.Next(0, maxJitterSeconds);
        return baseTtl.Add(TimeSpan.FromSeconds(jitter));
    }
}
```

---

## 3. Chống Cache Stampede Bằng Single-Flight (`SemaphoreSlim`)

Khi một cache key phổ biến bị hết hạn, hàng trăm request đồng thời ập vào để lấy dữ liệu đó. Dùng `SemaphoreSlim` để chỉ cho phép **1 request duy nhất** được quyền truy vấn Database và cập nhật Cache; các request khác xếp hàng chờ nhận kết quả.

```csharp
public sealed class CacheManager(
    IDistributedCache distributedCache,
    ILogger<CacheManager> logger)
{
    // Lưu ý: ConcurrentDictionary<string, SemaphoreSlim> KHÔNG tự dọn dẹp các key đã tạo.
    // CHỈ áp dụng mẫu này cho tập hợp Hot Key hữu hạn, cố định (Catalog, Settings, Trang chủ).
    // Với key động có cardinality cao (theo ID người dùng/session), xem hướng dẫn Striped Lock hoặc HybridCache bên dưới.
    private static readonly ConcurrentDictionary<string, SemaphoreSlim> Locks = new();

    public async Task<T> GetOrCreateAsync<T>(
        string key,
        Func<CancellationToken, Task<T>> factory,
        TimeSpan ttl,
        CancellationToken ct = default)
    {
        // 1. Thử đọc từ Cache lần đầu
        var cachedBytes = await distributedCache.GetAsync(key, ct);
        if (cachedBytes is not null)
        {
            return JsonSerializer.Deserialize<T>(cachedBytes)!;
        }

        // 2. Lấy hoặc tạo Semaphore cho key hiện tại
        var keyLock = Locks.GetOrAdd(key, _ => new SemaphoreSlim(1, 1));
        await keyLock.WaitAsync(ct);

        try
        {
            // 3. Double-check: Kiểm tra lại lần nữa phòng trường hợp thread trước vừa ghi xong
            cachedBytes = await distributedCache.GetAsync(key, ct);
            if (cachedBytes is not null)
            {
                return JsonSerializer.Deserialize<T>(cachedBytes)!;
            }

            // 4. Chỉ 1 thread duy nhất gọi Database
            logger.LogInformation("Cache miss cho key {Key}, truy vấn database...", key);
            var result = await factory(ct);

            // 5. Ghi vào Cache với Jitter TTL
            var finalTtl = CacheTtlHelper.WithJitter(ttl);
            var serialized = JsonSerializer.SerializeToUtf8Bytes(result);
            await distributedCache.SetAsync(key, serialized, new DistributedCacheEntryOptions
            {
                AbsoluteExpirationRelativeToNow = finalTtl
            }, ct);

            return result;
        }
        finally
        {
            keyLock.Release();
        }
    }
}
```

---

## 4. Chiến Lược Hủy Bỏ Cache (Cache Invalidation)

Không rải rác các lệnh xóa cache khắp các controller hoặc handler. Áp dụng quy tắc sau:

1. **Xóa theo Event (Event-Driven Invalidation)**:
   - Khi `ProductUpdatedEvent` được bắn ra, Event Handler tương ứng sẽ gọi hàm xóa cache `products:detail:{id}`.
2. **Quy tắc đặt Cache Key có thứ bậc**:
   - `tenant:{tenantId}:module:{moduleName}:resource:{id}`
   - Ví dụ: `tenant:10:catalog:products:detail:99`
3. **Tránh quét Pattern `KEYS *`**:
   - Trong Redis, lệnh `KEYS *` sẽ khóa cứng server đơn luồng. Chỉ xóa trực tiếp key đã biết hoặc dùng Sorted Set / Tag nếu cần xóa nhóm.

---

## 5. Cân Bằng Giữa Hiệu Năng Và Độ Phức Tạp Của Cache

1. **Chỉ áp dụng Single-Flight Lock cho Hot Keys hữu hạn (Tránh Rò Rỉ RAM)**:
   - `ConcurrentDictionary<string, SemaphoreSlim>` không tự thu hồi key cũ. Tuyệt đối không dùng cho key có cardinality vô hạn (ví dụ `user:{guid}`, `search:{query}`) vì sẽ gây rò rỉ bộ nhớ (Unbounded Memory Leak).
   - **Giải pháp 1 — Striped Lock (Khóa Băm Cố Định)**: Dùng một mảng cố định (ví dụ `SemaphoreSlim[64]`) và map key bằng `Math.Abs(key.GetHashCode()) % 64` để chặn stampede mà dung lượng RAM luôn cố định O(1).
   - **Giải pháp 2 — .NET 9 HybridCache**: Với .NET 9+, ưu tiên sử dụng `HybridCache` chính chủ từ Microsoft. Thư viện này tích hợp sẵn L1 (Memory) + L2 (Redis) cùng cơ chế single-flight stampede protection hoàn toàn tự động, giải phóng lập trình viên khỏi việc tự quản lý semaphore thủ công.
2. **Không áp dụng Dual-Delete nếu chỉ có Single Database**:
   - Kỹ thuật xóa cache 2 lần (Delay Dual Invalidation) chỉ có ý nghĩa khi hệ thống sử dụng cụm Database Master-Replica có độ trễ đồng bộ (Replication Lag). Với hệ thống 1 Database duy nhất, chỉ cần xóa cache 1 lần ngay sau khi transaction commit thành công.

---

## 6. Checklist Tự Kiểm Tra Khi Triển Khai Cache

- [ ] Cache Key có chứa đủ namespace và context người dùng (TenantId/UserId) để chống lộ dữ liệu chéo không?
- [ ] Mọi dữ liệu ghi vào Cache đều có thiết lập TTL và Jitter không?
- [ ] Các điểm truy cập nóng (Hot Paths) có cơ chế chống Cache Stampede không?
- [ ] Có phương án dự phòng (Fallback) khi Redis/Cache server tạm thời mất kết nối không?
- [ ] Dữ liệu nhạy cảm (Mật khẩu, Token bí mật) có bị vô tình lưu vào Cache không?

## Done when:
- Cơ chế Caching triển khai đúng mô hình Cache-Aside, có TTL hợp lý và cơ chế bảo vệ Database khỏi Cache Stampede.
- Tránh over-engineering: chỉ áp dụng chống Stampede cho Hot Keys và không dùng cơ chế xóa phức tạp trên hệ thống Single Database.

## Next step:
- Kiểm tra hiệu năng qua Benchmark / Load Test hoặc chuyển sang cấu hình Redis cụ thể (`infra-redis`).
