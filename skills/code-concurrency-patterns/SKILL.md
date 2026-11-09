---
description: Chiến lược xử lý đồng thời, Atomic CAS, hàng đợi cục bộ và phân tán
---

# Code Concurrency Patterns

Skill này cung cấp các pattern xử lý tranh chấp tài nguyên và đồng thời (concurrency) cao trong kiến trúc .NET và cơ sở dữ liệu.

## 1. Ma Trận Quyết Định Giải Pháp Đồng Thời

Chọn phương án dựa trên bản chất tài nguyên, quy mô và độ trễ chấp nhận:

| Chiến lược | Phạm vi | Độ trễ | Rủi ro chính | Ngữ cảnh phù hợp nhất |
|---|---|---|---|---|
| **Atomic CAS SQL** | Toàn cluster qua DB | Cực thấp (1 roundtrip) | Contention trên 1 row DB nếu traffic khổng lồ | Trừ tồn kho, ví tiền, counter giới hạn |
| **In-Memory Queue** | Cục bộ 1 instance | Không đáng kể | Chỉ bảo vệ trong phạm vi 1 process | Rate limit cục bộ, cache stampede |
| **Hybrid Admission** | RAM instance $\rightarrow$ Redis | Trung bình | Cần quản lý vòng đời lease trong RAM | Giảm tải cho Distributed Lock |
| **Distributed Lock** | Đa instance qua Redis | Cao (nhiều roundtrip) | Lock starvation, network partition, timeout | Đổi quà có giỏ hàng, transaction dài |

---

## 2. Atomic CAS Trên Database (Không Cần Distributed Lock)

Khi tài nguyên chỉ cần bảo vệ số lượng, dùng trực tiếp atomic conditional update thay vì bọc Redis Lock.

```csharp
// EF Core 7+ ExecuteUpdateAsync với điều kiện kiểm tra tồn kho
public async Task<bool> ReserveStockAsync(Guid giftId, int quantity, CancellationToken ct)
{
    int affected = await context.Gifts
        .Where(g => g.Id == giftId && (g.TotalQuantity - g.ReservedQuantity) >= quantity)
        .ExecuteUpdateAsync(s => s.SetProperty(
            g => g.ReservedQuantity,
            g => g.ReservedQuantity + quantity), ct);

    return affected > 0;
}
```

Nguyên tắc bắt buộc:
- Tuyệt đối không đọc ra bộ nhớ rồi mới kiểm tra `if (stock >= qty)`.
- Sử dụng trực tiếp câu lệnh cập nhật có điều kiện tại tầng cơ sở dữ liệu.
- Hoàn trả số lượng (rollback) trong cùng một transaction nếu các bước sau thất bại.

---

## 3. Hybrid Admission Queue (Xếp Hàng Nội Bộ Trước RedLock)

Khi nhiều luồng trên cùng một instance tranh chấp một khóa phân tán, xếp hàng nội bộ trong RAM trước khi gọi ra Redis.

```csharp
public sealed class ConcurrencyHandler : IConcurrencyHandler
{
    private static readonly ConcurrentDictionary<string, LocalQueueEntry> LocalQueues = new();
    private readonly IDistributedLockFactory redLockFactory;

    public async Task<TResult> LockedAsync<TResult>(
        string key,
        Func<Task<TResult>> action,
        TimeSpan timeout,
        CancellationToken ct)
    {
        using var cts = CancellationTokenSource.CreateLinkedTokenSource(ct);
        cts.CancelAfter(timeout);

        await using var localLease = await EnterLocalQueueAsync(key, cts.Token);
        await using var redLock = await redLockFactory.CreateLockAsync(key, timeout, cts.Token);

        if (!redLock.IsAcquired)
        {
            throw new ConcurrencyLockTimeoutException($"Không thể lấy khóa cho {key}");
        }

        return await action();
    }

    private static async Task<LocalQueueLease> EnterLocalQueueAsync(string key, CancellationToken ct)
    {
        var entry = LocalQueues.GetOrAdd(key, _ => new LocalQueueEntry());
        Interlocked.Increment(ref entry.RefCount);
        try
        {
            await entry.Semaphore.WaitAsync(ct);
            return new LocalQueueLease(key, entry);
        }
        catch
        {
            ReleaseEntry(key, entry);
            throw;
        }
    }

    private static void ReleaseEntry(string key, LocalQueueEntry entry)
    {
        if (Interlocked.Decrement(ref entry.RefCount) == 0)
        {
            LocalQueues.TryRemove(new KeyValuePair<string, LocalQueueEntry>(key, entry));
        }
    }

    private sealed class LocalQueueEntry
    {
        public SemaphoreSlim Semaphore { get; } = new(1, 1);
        public int RefCount;
    }

    private sealed class LocalQueueLease : IAsyncDisposable
    {
        private readonly string key;
        private LocalQueueEntry? entry;

        public LocalQueueLease(string key, LocalQueueEntry entry)
        {
            this.key = key;
            this.entry = entry;
        }

        public ValueTask DisposeAsync()
        {
            var cur = Interlocked.Exchange(ref entry, null);
            if (cur is not null)
            {
                cur.Semaphore.Release();
                ReleaseEntry(key, cur);
            }
            return ValueTask.CompletedTask;
        }
    }
}
```

---

## 4. Multi-Key Deterministic Sorting Tránh Deadlock

Khi một thao tác cần chiếm nhiều khóa phân tán cùng lúc, bắt buộc phải sắp xếp danh sách khóa theo thứ tự bảng chữ cái.

```csharp
List<string> sortedKeys = keys.Distinct().OrderBy(k => k, StringComparer.Ordinal).ToList();
```

Nguyên tắc:
- Loại bỏ các khóa trùng lặp bằng `.Distinct()`.
- Luôn chiếm khóa theo đúng thứ tự tăng dần.
- Luôn giải phóng khóa theo thứ tự ngược lại (LIFO).

---

## Done when:
- Chiến lược đồng thời được chọn đúng ma trận trade-off.
- Mọi thao tác tranh chấp tồn kho dùng atomic CAS hoặc có Local Admission Queue trước RedLock.

## Next step:
- Kiểm tra tính chịu tải của truy vấn bên trong critical section bằng test tải đồng thời.
