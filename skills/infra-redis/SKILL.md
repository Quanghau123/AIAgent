---
name: infra-redis
description: "Cẩm nang Redis thực chiến: cấu hình ConnectionMultiplexer an toàn, giải thuật Distributed Lock bằng Lua Script, Sliding Window Rate Limiting và cấu trúc dữ liệu nâng cao."
---

# Production Redis Architecture Playbook

Skill này cung cấp các mô hình ứng dụng Redis nâng cao cho .NET/C# sử dụng `StackExchange.Redis`. Mục tiêu cốt lõi: **Khai thác tối đa hiệu năng của Redis, triển khai Khóa Phân Tán an toàn tuyệt đối và ngăn chặn các thảm họa khóa luồng server.**

---

## 1. Cấu Hình `ConnectionMultiplexer` Chuẩn Sản Xuất

`ConnectionMultiplexer` là đối tượng nặng, tốn tài nguyên khởi tạo và được thiết kế để sống xuyên suốt vòng đời ứng dụng (Singleton).

### Cấu hình Startup tối ưu:
```csharp
public static IServiceCollection AddProductionRedis(
    this IServiceCollection services,
    IConfiguration configuration)
{
    var connectionString = configuration.GetConnectionString("Redis")
        ?? throw new InvalidOperationException("Thiếu cấu hình Redis connection string.");

    var options = ConfigurationOptions.Parse(connectionString);
    options.AbortOnConnectFail = false; // Không làm sập ứng dụng nếu Redis tạm thời chưa sẵn sàng
    options.ConnectTimeout = 5000;      // 5 giây timeout kết nối
    options.SyncTimeout = 3000;         // 3 giây timeout cho lệnh đồng bộ
    options.ConnectRetry = 3;

    var multiplexer = ConnectionMultiplexer.Connect(options);
    services.AddSingleton<IConnectionMultiplexer>(multiplexer);
    services.AddScoped(sp => sp.GetRequiredService<IConnectionMultiplexer>().GetDatabase());

    return services;
}
```

---

## 2. Distributed Lock An Toàn Tuyệt Đối (Dùng Lua Script)

### Cảnh báo lỗi chết người trong các implementation thông thường:
Nếu Client A lấy lock với TTL = 5 giây, nhưng tác vụ chạy mất 7 giây. Sau 5 giây, lock hết hạn và Client B nhảy vào lấy lock. Khi Client A chạy xong, Client A gọi `KeyDeleteAsync(lockKey)` $\rightarrow$ **Client A đã xóa nhầm lock của Client B!**

### Giải pháp chuẩn: Release Lock bằng Lua Script
Mỗi khi xin lock, Client phải tạo một `LockToken` ngẫu nhiên (Guid). Khi nhả lock, chỉ được xóa nếu giá trị trong Redis khớp đúng với Token của mình.

```csharp
public sealed class RedisDistributedLock(IDatabase redis)
{
    // Script Lua kiểm tra Token trước khi xóa một cách nguyên tử (Atomic)
    private const string ReleaseLockScript = @"
        if redis.call('get', KEYS[1]) == ARGV[1] then
            return redis.call('del', KEYS[1])
        else
            return 0
        end";

    public async Task<bool> ExecuteWithLockAsync(
        string resourceKey,
        TimeSpan expiry,
        Func<Task> action)
    {
        var lockKey = $"locks:{resourceKey}";
        var lockToken = Guid.NewGuid().ToString("N");

        // Xin lock với cờ When.NotExists (NX)
        bool acquired = await redis.StringSetAsync(
            lockKey,
            lockToken,
            expiry,
            When.NotExists);

        if (!acquired)
        {
            return false; // Tài nguyên đang bị khóa bởi tiến trình khác
        }

        try
        {
            await action();
            return true;
        }
        finally
        {
            // Nhả lock an toàn qua Lua Script
            await redis.ScriptEvaluateAsync(
                ReleaseLockScript,
                keys: [new RedisKey(lockKey)],
                values: [new RedisValue(lockToken)]);
        }
    }
}
```

---

## 3. Local Admission Queue Giảm Tải Cho RedLock

Khi hàng chục request trên cùng một server tranh chấp một key, không để tất cả gọi thẳng ra Redis.
Xếp hàng bằng `SemaphoreSlim(1, 1)` trong RAM trước, chỉ một luồng đại diện chiếm RedLock.

```csharp
public async Task<TResult> LockedWithLocalQueueAsync<TResult>(
    string key,
    Func<Task<TResult>> action,
    TimeSpan timeout,
    CancellationToken ct)
{
    using var cts = CancellationTokenSource.CreateLinkedTokenSource(ct);
    cts.CancelAfter(timeout);

    // Xếp hàng nội bộ trong RAM instance trước
    var entry = LocalQueues.GetOrAdd(key, _ => new LocalQueueEntry());
    Interlocked.Increment(ref entry.RefCount);
    try
    {
        await entry.Semaphore.WaitAsync(cts.Token);
        try
        {
            // Chỉ 1 luồng đại diện gọi Redis RedLock
            await using var redLock = await redLockFactory.CreateLockAsync(key, timeout, cts.Token);
            if (!redLock.IsAcquired) throw new TimeoutException($"Không thể lấy lock cho {key}");
            return await action();
        }
        finally
        {
            entry.Semaphore.Release();
        }
    }
    finally
    {
        if (Interlocked.Decrement(ref entry.RefCount) == 0)
        {
            LocalQueues.TryRemove(new KeyValuePair<string, LocalQueueEntry>(key, entry));
        }
    }
}
```

---

## 4. Multi-Key Deterministic Sorting Tránh Deadlock

Khi lock nhiều key cùng lúc, luôn sắp xếp khóa theo thứ tự bảng chữ cái để tránh deadlock ABBA giữa các node:

```csharp
List<string> sortedKeys = keys.Distinct().OrderBy(k => k, StringComparer.Ordinal).ToList();
```

---

## 5. Sliding Window Rate Limiter Bằng Sorted Set (ZSET)

Mô hình giới hạn tần suất gọi API (Rate Limiting) mượt mà, loại bỏ nhược điểm của Fixed Window:

```csharp
public sealed class RedisRateLimiter(IDatabase redis)
{
    public async Task<bool> IsRequestAllowedAsync(
        string clientIdentifier,
        int maxRequests,
        TimeSpan window)
    {
        var key = $"ratelimit:{clientIdentifier}";
        var nowTicks = DateTime.UtcNow.Ticks;
        var windowStartTicks = nowTicks - window.Ticks;

        var transaction = redis.CreateTransaction();

        // 1. Dọn dẹp các request cũ ngoài cửa sổ thời gian
        _ = transaction.SortedSetRemoveRangeByScoreAsync(key, 0, windowStartTicks);

        // 2. Thêm request hiện tại vào Sorted Set
        _ = transaction.SortedSetAddAsync(key, nowTicks.ToString(), nowTicks);

        // 3. Đếm số lượng request còn lại trong cửa sổ
        var countTask = transaction.SortedSetLengthAsync(key);

        // 4. Gia hạn TTL cho key
        _ = transaction.KeyExpireAsync(key, window);

        await transaction.ExecuteAsync();

        return await countTask <= maxRequests;
    }
}
```

---

## 6. Bảng Tra Cứu Cấu Trúc Dữ Liệu Redis (Data Structure Guide)

| Cấu trúc | Lệnh chính | Trường hợp sử dụng tối ưu |
|---|---|---|
| **String** | `GET`, `SET`, `INCR` | Cache payload JSON, Token phiên làm việc, Distributed Lock, Bộ đếm số lượng. |
| **Hash** | `HGET`, `HSET`, `HGETALL` | Lưu trữ object dạng phẳng (User Profile, Shopping Cart) để update từng trường mà không cần deserialize toàn bộ. |
| **Sorted Set** | `ZADD`, `ZRANGEBYSCORE` | Bảng xếp hạng (Leaderboard), Sliding Window Rate Limiting, Hàng đợi ưu tiên theo thời gian. |
| **Stream** | `XADD`, `XREADGROUP`, `XACK` | Hàng đợi tin nhắn bền vững (Durable Messaging), Event Sourcing nhẹ có hỗ trợ Consumer Groups. |

---

## 7. Những Anti-Patterns Cấm Kỵ Với Redis

1. **Tuyệt đối cấm chạy `KEYS *` trên Production**:
   - Lệnh `KEYS` duyệt toàn bộ cơ sở dữ liệu và khóa cứng Redis server.
   - Thay vào đó, luôn quản lý key cụ thể hoặc sử dụng `SCAN` nếu bắt buộc phải bảo trì.
2. **Không lưu trữ Payload quá lớn (> 1MB)**:
   - Redis là đơn luồng (Single-threaded). Một payload khổng lồ sẽ làm nghẽn toàn bộ các kết nối khác.
3. **Không dùng Pub/Sub cho các tác vụ tài chính sống còn**:
   - Redis Pub/Sub theo cơ chế "Fire and Forget" (không lưu trữ tin nhắn). Nếu Subscriber offline đúng lúc message bắn ra, dữ liệu sẽ mất vĩnh viễn. Khi cần độ tin cậy, dùng Redis Streams hoặc RabbitMQ.

4. **Không cài đặt Watchdog ngầm gia hạn Lock phức tạp**:
   - Tránh việc sinh ra background thread liên tục gọi Redis gia hạn lock, gây bão traffic nội bộ và nguy cơ "Zombie Lock" nếu code bị treo. Thay vào đó, thiết kế critical section cực ngắn (< 500ms) và để timeout tự nhiên.

---

## Done when:
- Cấu hình Redis sử dụng Singleton ConnectionMultiplexer, và các thao tác Lock/Rate Limit sử dụng script nguyên tử (Atomic).
- Critical section của Distributed Lock được giữ ngắn (< 500ms) và không gọi I/O bên ngoài trong phạm vi lock.

## Next step:
- Tích hợp lớp bảo vệ Redis vào tầng Application/Middleware hoặc kiểm tra tính đúng đắn qua Unit/Integration Test.
