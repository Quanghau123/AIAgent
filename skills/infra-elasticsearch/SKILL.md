---
name: infra-elasticsearch
description: "Guide Elasticsearch indexes, mappings, aliases, bulk work, refreshes, and query boundaries."
---

# Elasticsearch Pattern

> Nếu repo có `Infrastructure/Facades/ElasticSearch` hoặc ES facade tương tự, đọc thêm `skills/ops-facade-reuse/SKILL.md` trước khi implement; ưu tiên mapper/base/index abstraction có sẵn thay vì tự cấu hình ES mapping trong service.

## Project Binding Section

| Placeholder | Project-specific value |
|---|---|
| `<ElasticClient>` | IElasticClient / ElasticsearchClient |
| `<IndexPrefix>` | Prefix index theo project |
| `<IndexSettingsMapper>` | Mapping/settings builder nếu có |
| `<ElasticRepository>` | Repository wrapper nếu có |
| `<IlmSettings>` | ILM settings nếu có |

---

## Nguyên tắc cốt lõi

- Elasticsearch không thay thế RDBMS cho mọi bài toán.
- ES phù hợp cho search, analytics, log/event documents, và read model tối ưu theo query.
- Không ép mọi CRUD list sang ES nếu DB query đủ tốt.

---

## Khi nào nên dùng Elasticsearch

- full-text search
- filter/search đa tiêu chí trên document lớn
- log/activity/event search
- read model cần scoring, fuzzy, aggregation

## Khi nào DB hợp lý hơn

- transactional CRUD thường ngày
- strong consistency ngay-lập-tức là bắt buộc
- query đơn giản theo PK/FK/index relational

---

## Index Design

- Mỗi index/document shape phải bám use case query thật
- Dùng alias/prefix nếu project có nhiều env/tenant/version
- Mapping phải explicit cho field quan trọng

Không nên:

- index nguyên entity graph chỉ vì “đỡ nghĩ”
- để dynamic mapping trôi tự do cho field quan trọng

---

## Sync Strategy: DB và ES

Không có một cách đúng cho mọi hệ thống.

Các hướng thường gặp:

- write DB trước, sync ES async sau
- outbox/event-driven sync
- ES là source chính cho log/search documents không cần DB transactional

Rules:

- Nếu DB mới là source of truth, phải chấp nhận eventual consistency ở ES.
- Không để business critical transactional rule phụ thuộc vào document search chưa sync xong.

### Read-After-Write Consistency & Related Outbox Targets

Một entity con (như `RedemptionHistory`) khi thay đổi thường có document riêng.
Tuy nhiên, thay đổi đó cũng làm thay đổi dữ liệu của entity cha (như tồn kho `Gift`).
Nếu chỉ cập nhật document của chính nó mà bỏ qua document liên quan, dữ liệu tìm kiếm sẽ bị lệch (stale read).

Quy tắc xử lý Outbox chuẩn:
1. **Duyệt toàn bộ Dependency/Related Target Providers:** Ngay cả khi entity có document riêng, vẫn phải phát sinh message cập nhật cho các document tổng hợp liên quan.
2. **Debounce & Deduplication:** Trước khi gọi Elasticsearch Bulk API, gom nhóm các message cùng `(DocumentType, EntityId)` để tránh bão ghi đè lặp lại vào cùng một document.

---

## Repository / Client Boundary

- Có thể dùng wrapper/repository cho ES nếu project muốn chuẩn hóa prefix, alias, infra-logging, error handling.
- Có thể gọi client trực tiếp ở module hẹp nếu wrapper generic làm mờ query semantics.

Không nên ép abstraction quá sớm nếu query DSL khác nhau nhiều giữa các use case.

---

## Refresh Strategy

Không phải mọi write đều cần refresh ngay.

- `Refresh.False`: throughput tốt hơn, chấp nhận search chưa thấy ngay
- `Refresh.WaitFor`: khi cần thấy dữ liệu sớm hơn
- refresh tức thì chỉ nên dùng khi business flow thật sự cần

Rules:

- Đừng refresh aggressively cho bulk/ingest path nếu không cần.
- Tách nhu cầu write throughput và read-after-write consistency cho rõ.

---

## Bulk Operations

Phù hợp dùng bulk khi:

- reindex
- sync nhiều documents
- ingest batch lớn

Rules:

- chunk batch hợp lý
- log lỗi từng batch
- không assume bulk thành công toàn phần

---

## Alias / Versioning / ILM

- Alias hữu ích cho rollover, reindex, zero-downtime swap
- ILM hữu ích cho logs/time-series
- Không phải mọi index business data đều cần ILM phức tạp

---

## Query Design

- Chỉ trả field cần dùng
- Tách filter vs full-text scoring rõ ràng
- Deep pagination lớn có thể tốn kém; cân nhắc search-after/scroll khi phù hợp

Không ép scroll/search-after cho UI CRUD đơn giản nếu page depth nhỏ.

---

## Observability

- Log index name/alias quan trọng
- Đo latency, error rate
- Bắt lỗi mapping/sync sớm

---

## Nếu project dùng stack cụ thể

### Nếu dùng NEST / `IElasticClient`

- Có thể bọc client bằng wrapper để chuẩn hóa prefix, alias, error handling, bulk helpers.
- Không bắt buộc phải bọc mọi query; query phức tạp có thể viết rõ tại module nếu wrapper generic làm mờ semantics.

### Nếu project có index settings mapper / attribute scan

- Hợp lý khi có nhiều document types cần map settings/index template theo convention.
- Không nên scan quá “magic” nếu team khó trace index nào map từ đâu.

### Nếu project có ILM / rollover

- Rất hợp cho log/event/time-series index.
- Không phải business index nào cũng cần ILM.

---

## Mẫu code

### Mẫu đăng ký client

```csharp
services.AddSingleton<IElasticClient>(provider =>
{
    ElasticsearchSettings settings = provider.GetRequiredService<IOptions<DatabaseSettings>>().Value.ElasticsearchSettings;

    ConnectionSettings connectionSettings = new(new Uri(settings.Nodes[0]))
        .BasicAuthentication(settings.Username, settings.Password)
        .RequestTimeout(TimeSpan.FromMinutes(2))
        .ThrowExceptions();

    return new ElasticClient(connectionSettings);
});
```

### Mẫu search query

```csharp
ISearchResponse<ActivityDocument> response = await elasticClient.SearchAsync<ActivityDocument>(s => s
    .Index("activity_logs")
    .Query(q => q
        .Bool(b => b
            .Filter(
                f => f.Term(x => x.TenantId, tenantId),
                f => f.DateRange(r => r.Field(x => x.CreatedAt).GreaterThanOrEquals(from)))))
    .Sort(x => x.Descending(f => f.CreatedAt))
    .Size(100), cancellationToken);
```

### Mẫu bulk index

```csharp
BulkResponse response = await elasticClient.BulkAsync(b => b
    .Index("activity_logs")
    .IndexMany(documents)
    .Refresh(Refresh.False), cancellationToken);
```

---

## Things to Avoid

| Rule | Why |
| --- | --- |
| Dùng ES thay DB cho transactional CRUD thông thường | Tăng complexity và mất consistency |
| Dynamic mapping tự do cho field quan trọng | Dễ drift schema search |
| Refresh sau mọi write | Giảm throughput mạnh |
| Index quá nhiều field không có query use case | Tốn storage và khó maintain |
| Phụ thuộc search result cho transactional rule tức thời | Dễ sai do eventual consistency |

## Done when:
- Các truy vấn tìm kiếm hoặc chỉ mục Elasticsearch được cấu hình đúng mapping, có alias và tối ưu bulk/filter.

## Next step:
- Kiểm tra kết quả truy vấn tìm kiếm hoặc thiết lập worker đồng bộ dữ liệu nền từ Database sang Elasticsearch.
