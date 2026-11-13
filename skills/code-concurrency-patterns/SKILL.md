---
name: code-concurrency-patterns
description: Chiến lược xử lý đồng thời, Atomic CAS, hàng đợi cục bộ và phân bổ hạn ngạch đa cụm
---

# Code Concurrency Patterns

Skill này cung cấp các pattern xử lý tranh chấp tài nguyên và đồng thời (concurrency) cao trong kiến trúc .NET, cơ sở dữ liệu và hệ thống phân tán.

---

## 1. Ma Trận Quyết Định Giải Pháp Đồng Thời

Chọn phương án dựa trên bản chất tài nguyên, quy mô và độ trễ chấp nhận:

| Chiến lược | Phạm vi | Độ trễ | Rủi ro chính | Ngữ cảnh phù hợp nhất |
|---|---|---|---|---|
| **Atomic CAS SQL** | Toàn cluster qua DB | Cực thấp (1 roundtrip) | Contention trên 1 row DB nếu traffic khổng lồ | Trừ tồn kho, ví tiền, counter giới hạn |
| **In-Memory Queue** | Cục bộ 1 instance | Không đáng kể | Chỉ bảo vệ trong phạm vi 1 process | Rate limit cục bộ, cache stampede |
| **Hybrid Admission** | RAM instance $\rightarrow$ Redis | Trung bình | Cần quản lý vòng đời lease trong RAM | Giảm tải cho Distributed Lock |
| **Distributed Lock** | Đa instance qua Redis | Cao (nhiều roundtrip) | Lock starvation, network partition, timeout | Đổi quà có giỏ hàng, transaction dài |
| **Quota Partitioning** | Đa cụm Offline / Cloud | Cực thấp tại chỗ | Hết quota sớm ở 1 cụm dù cụm khác còn | Sự kiện onsite, air-gapped, mạng chập chờn |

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

## 3. Phân Bổ Hạn Ngạch Độc Lập Cho Hệ Thống Đa Cụm (Quota Partitioning)

### Bài học thực tế:
Theo định lý CAP, khi hai cụm mạng bị chia cắt, không thể dùng chung một bộ đếm tồn kho. Nếu cả hai cùng bán cạn kho trong lúc mất mạng, bán vượt (over-redemption) chắc chắn xảy ra. Việc cố tình gộp kho sau sự kiện chỉ dẫn đến nạp khống ảo hoặc thu hồi sai.

### Cơ chế phân bổ:
1. **Chia nhỏ hạn ngạch trước sự kiện**:
   - Kho tổng có 1.000 phần quà $\rightarrow$ Cụm Cloud cấp quota 600, Cụm Onsite sự kiện cấp quota 400 (`AssignedQuota = 400`).
2. **Thực thi Atomic CAS cục bộ**:
   - Mỗi cụm chỉ trừ vào hạn ngạch độc lập của chính mình (`LocalRemainingQuota`).
   - Khi hết quota cục bộ, quầy onsite báo hết hàng tại quầy.
3. **Kết quả**: Triệt tiêu 100% rủi ro âm kho và không bao giờ phải chạy script sửa dữ liệu sau sự kiện.

---

## 4. Hybrid Admission Queue (Xếp Hàng Nội Bộ Trước RedLock)

Khi nhiều luồng trên cùng một instance tranh chấp một khóa phân tán, xếp hàng nội bộ trong RAM trước khi gọi ra Redis để giảm bão kết nối.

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

    // Đồng bộ hóa cặp thao tác GetOrAdd+RefCount và RefCount+Remove để tránh TOCTOU.
    private static readonly object LocalQueuesGate = new();

    private static async Task<LocalQueueLease> EnterLocalQueueAsync(string key, CancellationToken ct)
    {
        LocalQueueEntry entry;
        lock (LocalQueuesGate)
        {
            entry = LocalQueues.GetOrAdd(key, _ => new LocalQueueEntry());
            entry.RefCount++;
        }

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
        lock (LocalQueuesGate)
        {
            if (--entry.RefCount == 0 &&
                LocalQueues.TryGetValue(key, out var current) &&
                ReferenceEquals(current, entry))
            {
                LocalQueues.TryRemove(key, out _);
            }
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

> **Lưu ý:** `GetOrAdd` và việc xóa entry khi `RefCount` về 0 phải chung một khóa bảo vệ. Nếu tách hai thao tác, request mới có thể lấy entry cũ ngay trước khi request cuối xóa nó, rồi bị kẹt trên một semaphore không còn nằm trong dictionary (TOCTOU). Với key động hoặc cardinality cao, ưu tiên dùng thư viện keyed-lock đã kiểm chứng như `AsyncKeyedLock`. Cấu hình cleanup hoặc pool theo tài liệu của thư viện.

---

## 5. Multi-Key Deterministic Sorting Tránh Deadlock

Khi một thao tác cần chiếm nhiều khóa phân tán cùng lúc (ví dụ đổi giỏ hàng gồm nhiều loại quà), bắt buộc phải sắp xếp danh sách khóa theo thứ tự bảng chữ cái trước khi chiếm khóa.

```csharp
List<string> sortedKeys = keys.Distinct().OrderBy(k => k, StringComparer.Ordinal).ToList();
```

Nguyên tắc:
- Loại bỏ các khóa trùng lặp bằng `.Distinct()`.
- Luôn chiếm khóa theo đúng thứ tự tăng dần.
- Luôn giải phóng khóa theo thứ tự ngược lại (LIFO).

---

## 6. Quy Tắc Tinh Gọn Hiệu Năng: Ngăn Chặn Over-Engineering Trong Khóa Phân Tán

Mọi giải pháp đồng thời phải tuân thủ 3 nguyên tắc bất biến sau để tránh over-engineering (như Lock Watchdog gây bão mạng hay Dictionary rò rỉ RAM).

1. **Giới hạn thời gian Critical Section ($< 500ms$)**:
   - Bên trong phạm vi giữ khóa phân tán, **tuyệt đối không gọi I/O bên ngoài** (không gọi HTTP API bên thứ ba, không render file, không gửi mail).
   - Chỉ thực hiện truy vấn và cập nhật Database nhanh nhất có thể rồi nhả khóa ngay lập tức. Khi Critical Section duy trì dưới $500ms$, bài toán gia hạn khóa (Lock Renewal) tự động được triệt tiêu mà không cần Watchdog ngầm.
2. **Fail-Fast và Rollback thay vì cố duy trì khóa**:
   - Thiết lập TTL khóa phân tán ở mức an toàn (ví dụ 5s - 10s) kết hợp CancellationToken nội bộ ngắn hạn. Nếu tác vụ vượt quá ngưỡng này, buộc Fail-Fast và hủy bỏ (Rollback) thay vì cố gia hạn khóa gây nguy cơ Zombie Lock khóa cứng hệ thống.
3. **Ưu tiên Atomic CAS trên Database cho quy mô đơn giản**:
   - Với hệ thống vừa và nhỏ (Single Database, 1-3 instances), **ưu tiên 100% Atomic CAS SQL** trực tiếp tại cơ sở dữ liệu (Mục 2). Giải pháp này đạt hiệu năng cao nhất, 0 tốn roundtrip Redis và loại bỏ hoàn toàn nguy cơ rò rỉ bộ nhớ hoặc lệch đồng hồ phân tán.

---

## Done when:
- Chiến lược đồng thời được chọn đúng ma trận trade-off và phù hợp với quy mô thực tế.
- Mọi thao tác tranh chấp tồn kho ưu tiên atomic CAS SQL; chỉ dùng RedLock cho transaction dài hoặc đa cụm với critical section < 500ms.
- Tuyệt đối không dùng LWW hay chia sẻ bộ đếm giữa các cụm khi mạng bị phân mảnh.

## Next step:
- Kiểm tra tính chịu tải của truy vấn bên trong critical section bằng test tải đồng thời.
