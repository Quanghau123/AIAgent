name: cache
description: Pattern cache cho backend .NET: memory cache, distributed cache, cache-aside, invalidation, TTL, cache key, stampede, và khi nào không nên cache. Load khi thêm cache cho query, settings, lookup, dashboard, hoặc optimization read path.

# Cache Pattern

> Nếu repo có `Infrastructure/Facades/Cache` hoặc cache facade tương tự, đọc thêm `agent/skills/facade-reuse/SKILL.md` trước khi implement; ưu tiên key helper/settings/cache abstraction có sẵn thay vì hard-code key hoặc tạo helper mới.

## Project Binding Section

| Placeholder | Project-specific value |
|---|---|
| `<CacheService>` | Cache abstraction nếu có |
| `<DistributedCache>` | IDistributedCache / Redis-backed cache |
| `<MemoryCache>` | IMemoryCache |
| `<CacheKeyBuilder>` | Cache key helper nếu có |
| `<CacheSettings>` | Options class cho cache |

---

## Nguyên tắc cốt lõi

- Cache là optimization layer, không phải source of truth.
- Chỉ cache khi có access pattern rõ hoặc bottleneck thật.
- Không phải mọi read path đều cần cache.

---

## Chọn loại cache

### Memory cache

Phù hợp khi:

- chỉ cần cache trong một process/node
- data nhỏ
- lookup/config ít thay đổi

### Distributed cache

Phù hợp khi:

- nhiều node/app instance
- cần chia sẻ cache giữa instances
- muốn survive restart tốt hơn memory cache

Rules:

- Memory cache không phù hợp làm shared invalidation giữa nhiều node.
- Distributed cache không phải lúc nào cũng đáng giá cho data rất rẻ để tính.

---

## Cache-aside là default hợp lý

Flow phổ biến:

1. đọc cache
2. miss thì đọc source of truth
3. ghi cache
4. trả data

Không phải mọi project phải dùng write-through/write-behind. Cache-aside thường dễ hiểu và dễ debug hơn cho backend CRUD/read-heavy.

---

## Khi nào nên cache

- read-heavy, write-light
- lookup/reference data
- expensive query hoặc expensive external call
- dashboard/summary chấp nhận stale ngắn

## Khi nào không nên cache

- data thay đổi liên tục và stale rất nhạy cảm
- query rất rẻ
- cache invalidation phức tạp hơn lợi ích nhận được

---

## TTL & Invalidation

Không có một TTL đúng cho mọi loại data.

- config/reference ổn định: TTL dài hơn
- dashboard/tổng hợp: TTL ngắn
- sensitive state: có thể không cache hoặc phải invalidate rất rõ

Invalidation có thể dùng:

- xóa key khi write thành công
- versioned key
- namespace/prefix invalidation
- short TTL để giảm rủi ro stale

Rules:

- Nếu write path không invalidate được đáng tin, phải chấp nhận stale hoặc không cache.
- Không set TTL tùy tiện mà không biết freshness requirement.

---

## Cache Key Design

- Key phải deterministic
- Có namespace/prefix rõ
- Include dimension quan trọng: tenant, locale, user scope, query shape nếu cần

Không nên:

- key quá mơ hồ
- bỏ quên tenant/user scope làm leak dữ liệu
- serialize raw object bừa bãi vào key

---

## Stampede / Thundering Herd

Khi key hot hết hạn cùng lúc, có thể xảy ra stampede.

Các hướng giảm rủi ro:

- jitter TTL
- single-flight / per-key lock
- background refresh
- stale-while-revalidate nếu bài toán chấp nhận stale

Không phải project nào cũng cần triển khai đầy đủ; chỉ thêm khi hot path thật sự gặp vấn đề.

---

## Serialization & Payload Size

- Cache payload nên vừa đủ
- Không cache graph quá lớn nếu chỉ cần vài field
- Version payload/schema nếu contract dễ thay đổi

---

## Observability

- Nên có cách đo hit/miss cho cache quan trọng
- Log invalidate quan trọng nếu cần trace
- Không log payload nhạy cảm

---

## Nếu project dùng stack cụ thể

### Nếu dùng `IMemoryCache`

- Hợp cho single-node cache hoặc object nhẹ theo process.
- Không dùng để giả lập shared cache giữa nhiều pod/node.

### Nếu dùng `IDistributedCache`

- Hợp khi project đã có Redis/distributed store phía sau.
- API đơn giản, dễ dùng cho cache-aside.
- Nếu cần cấu trúc Redis nâng cao, lock, counter, sorted set thì nên đọc thêm `skills/redis/SKILL.md`.

### Nếu project có cache wrapper riêng

- Wrapper hợp lý khi cần chuẩn hóa key prefix, serialization, metrics, fallback provider.
- Không cần ép wrapper generic nếu project nhỏ và `IMemoryCache`/`IDistributedCache` đã đủ rõ.

---

## Mẫu code

### Mẫu cache-aside với `IDistributedCache`

```csharp
public async Task<ProductResponse?> GetAsync(Guid id, CancellationToken cancellationToken = default)
{
    string cacheKey = $"products:detail:{id}";

    ProductResponse? cached = await cacheService.GetAsync<ProductResponse>(cacheKey);
    if (cached is not null)
    {
        return cached;
    }

    ProductResponse? response = await repositoryWrapper.Repository<Product>()
        .Find(x => x.Id == id, isAsNoTracking: true)
        .ProjectTo<ProductResponse>(mapper.ConfigurationProvider)
        .FirstOrDefaultAsync(cancellationToken);

    if (response is not null)
    {
        await cacheService.SetAsync(cacheKey, response, TimeSpan.FromMinutes(10));
    }

    return response;
}
```

### Mẫu invalidate sau write

```csharp
await repositoryWrapper.Repository<Product>().UpdateAsync(entity, cancellationToken);
await cacheService.RemoveAsync($"products:detail:{entity.Id}");
```

### Mẫu key builder

```csharp
public static class CacheKeys
{
    public static string ProductDetail(Guid id) => $"products:detail:{id}";
    public static string ProductSearch(string tenant, int page, int size) => $"products:search:{tenant}:{page}:{size}";
}
```

---

## Things to Avoid

| Rule | Why |
| --- | --- |
| Cache trước khi biết bottleneck | Tăng complexity vô ích |
| Dùng cache như source of truth | Dễ sai dữ liệu |
| Key không có tenant/user scope khi cần | Rò rỉ dữ liệu |
| Cache object graph quá lớn | Tốn memory/bandwidth |
| Không có invalidation hoặc TTL rõ | Dễ stale khó debug |
