name: redis
description: Pattern dùng Redis trong backend .NET: connection multiplexer, cache vs data structure, TTL, lock, counter, pub/sub, key naming, và khi nào Redis phù hợp hơn DB/memory cache. Load khi thêm RedisDbContext, IConnectionMultiplexer, distributed state, lock, counter, hoặc lightweight coordination.

# Redis Pattern

> Nếu repo có `Infrastructure/Facades/RedisStreams` hoặc Redis facade tương tự, đọc thêm `agent/skills/facade-reuse/SKILL.md` trước khi implement; ưu tiên `IRedisStreamService`, worker base, message models, DLQ/ack/retry convention có sẵn thay vì tự thao tác Redis raw.

## Project Binding Section

| Placeholder | Project-specific value |
|---|---|
| `<RedisDbContext>` | Abstraction bọc `IDatabase` / `IServer` |
| `<ConnectionMultiplexer>` | IConnectionMultiplexer |
| `<RedisSettings>` | Options/config |
| `<KeyBuilder>` | Redis key helper nếu có |

---

## Nguyên tắc cốt lõi

- Redis là in-memory data store đa dụng, không chỉ để cache.
- Nhưng Redis cũng không phải source of truth mặc định cho mọi business data.
- Chọn Redis vì đúng use case, không chỉ vì “nhanh”.

---

## Khi nào Redis phù hợp

- distributed cache
- short-lived session/state
- rate limit / counter
- distributed lock
- lightweight coordination
- pub/sub tạm thời

## Khi nào DB hoặc queue phù hợp hơn

- dữ liệu transactional lâu dài
- cần query relational phức tạp
- cần durable message processing mạnh

---

## Connection Pattern

- Dùng một `IConnectionMultiplexer` dùng chung toàn app
- Tạo abstraction mỏng để lấy `IDatabase` hoặc helper cần thiết nếu project muốn chuẩn hóa

Không nên:

- tạo connection mới cho mỗi operation

---

## Key Design

- namespace/prefix rõ
- include tenant/user/resource dimension nếu cần
- thống nhất naming policy

Không nên:

- hard-code key format khắp nơi
- key thiếu scope dẫn tới collision/leak dữ liệu

---

## TTL Strategy

- Cache/session/token tạm thời: nên có TTL
- Counter/lock/pubsub state: TTL tùy semantics
- Không phải mọi key đều cần sống vô hạn

Rules:

- Lock key nên có expiry để tránh dead lock logic
- Session-like key không nên không-expire nếu domain không yêu cầu

---

## Redis Data Structure Selection

- String: cache payload, simple value, token
- Hash: grouped fields nhẹ
- Set/Sorted Set: membership/ranking/window
- List/Stream: queue-ish/log-ish use case

Không ép mọi use case dùng string JSON nếu structure native hợp lý hơn.

---

## Locking

Redis lock có ích khi:

- cần ngăn nhiều node xử lý cùng một logical task
- cache rebuild hoặc recurring job overlap nguy hiểm

Nhưng:

- lock không thay transaction DB
- lock phải có expiry
- nên có ownership/release pattern rõ nếu flow phức tạp

---

## Pub/Sub vs Durable Messaging

Redis pub/sub phù hợp cho signal nhẹ, ephemeral event, fanout đơn giản.

Không phù hợp nếu:

- cần guaranteed durable processing
- consumer offline vẫn phải nhận lại message

Khi cần durability hơn, cân nhắc queue/broker/stream phù hợp hơn.

---

## Observability

- log key namespace/operation khi cần debug
- không log payload nhạy cảm
- đo hit/miss hoặc lock contention ở hot path nếu cần

---

## Nếu project dùng stack cụ thể

### Nếu dùng StackExchange.Redis

- Dùng một `IConnectionMultiplexer` singleton.
- Có thể tạo `RedisDbContext`/wrapper mỏng để lấy `IDatabase` và `IServer`.

### Nếu chỉ dùng Redis làm backend cho `IDistributedCache`

- Dùng `skills/cache/SKILL.md` làm guide chính cho cache strategy.
- Chỉ đọc skill này khi bắt đầu cần key/data structure/lock/pubsub ở mức thấp hơn.

### Nếu project dùng Redis cho lock hoặc coordination

- Nên có abstraction riêng cho distributed lock.
- Không rải `StringSet` với `When.NotExists` lung tung trong business code nếu dùng thường xuyên.

---

## Mẫu code

### Mẫu đăng ký connection

```csharp
ConnectionMultiplexer connection = ConnectionMultiplexer.Connect(redisSettings.ConnectionConfiguration());
services.AddSingleton<IConnectionMultiplexer>(connection);
services.AddScoped<IRedisDbContext, RedisDbContext>();
```

### Mẫu đọc/ghi key đơn giản

```csharp
IDatabase redis = redisDbContext.GetDatabase();

await redis.StringSetAsync($"devices:last-seen:{deviceId}", DateTime.UtcNow.ToString("O"), TimeSpan.FromMinutes(10));
RedisValue value = await redis.StringGetAsync($"devices:last-seen:{deviceId}");
```

### Mẫu distributed lock mức cơ bản

```csharp
bool acquired = await redis.StringSetAsync(
    key: $"locks:jobs:rebuild-dashboard",
    value: Environment.MachineName,
    expiry: TimeSpan.FromMinutes(5),
    when: When.NotExists);

if (!acquired)
{
    return;
}

try
{
    await jobService.ExecuteAsync(cancellationToken);
}
finally
{
    await redis.KeyDeleteAsync("locks:jobs:rebuild-dashboard");
}
```

---

## Things to Avoid

| Rule | Why |
| --- | --- |
| Tạo `ConnectionMultiplexer` cho mỗi call | Rất tốn tài nguyên |
| Dùng Redis như DB chính mà không có model phù hợp | Dễ drift và khó maintain |
| Không đặt TTL cho key tạm thời/lock | Dễ rò rỉ state |
| Dùng pub/sub cho workflow cần durability mạnh | Mất message khi consumer offline |
| Hard-code key format khắp codebase | Khó maintain và dễ collision |
