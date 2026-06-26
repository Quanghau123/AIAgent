name: repository
description: Pattern Repository và Unit of Work. Bao gồm repository abstraction, Unit of Work, query projection, read/write patterns, tracking rules, filter/search/sort/pagination pipeline, transaction, domain query extension methods, và các quy tắc query. Load khi viết bất kỳ service/use-case method nào có tương tác DB. Liên quan: `skills/ef-core/SKILL.md` cho entity/schema setup.

# Pattern Repository / Unit of Work

> Nếu repo có `Infrastructure/Facades` hoặc shared infrastructure tương tự, đọc thêm `agent/skills/facade-reuse/SKILL.md` trước khi implement để ưu tiên `IRepositoryWrapper`, `IRepositoryBase<T>`, query extensions và transaction wrapper có sẵn.

## Project Binding Section

> Section này bind convention riêng của từng project.
> Khi áp dụng sang project khác, chỉ thay phần binding này, không sửa core pattern.

| Placeholder                        | Project-specific value                                                  |
| ---------------------------------- | ----------------------------------------------------------------------- |
| `<UnitOfWorkAbstraction>`          | Unit of Work abstraction, ví dụ: `IRepositoryWrapper`                   |
| `<RepositoryAbstraction<TEntity>>` | Typed repository abstraction, ví dụ: `IRepositoryBase<TEntity>`         |
| `<DbContext>`                      | DbContext chính nếu cần reference ở Infrastructure                      |
| `<Entity>`                         | Entity đang thao tác                                                    |
| `<EntityResponse>`                 | Response DTO của entity                                                 |
| `<CreateEntityRequest>`            | Request tạo mới                                                         |
| `<UpdateEntityRequest>`            | Request cập nhật                                                        |
| `<SearchEntityRequest>`            | Request tìm kiếm/phân trang                                             |
| `<QueryRequestBase>`               | Base request cho filter/search/sort/pagination, ví dụ: `QueryContainer` |
| `<PaginationResponse>`             | Response phân trang chuẩn của project                                   |
| `<MappingLibrary>`                 | Mapping library, ví dụ: AutoMapper, Mapster, manual mapping             |
| `<ProjectionMethod>`               | Projection API, ví dụ: `ProjectTo`, `ProjectToType`, `Select`           |
| `<MappingConfiguration>`           | Mapping config/context, ví dụ: `mapper.ConfigurationProvider`           |
| `<DefaultSortField>`               | Sort mặc định, ví dụ: `CreatedAt`                                       |
| `<DefaultSortDirection>`           | Sort direction mặc định, ví dụ: `desc`                                  |
| `<NotFoundException>`              | Exception khi không tìm thấy dữ liệu                                    |
| `<MessageProvider>`                | Message/error provider, ví dụ: `Messages<TEntity>.NotFound()`           |
| `<ValidationExtensionsFolder>`     | Folder chứa domain query/validation extensions                          |
| `<FilterExtension>`                | Extension apply filter                                                  |
| `<SortExtension>`                  | Extension apply sort                                                    |
| `<SearchExtension>`                | Extension apply search                                                  |
| `<PaginationExtension>`            | Extension convert query sang paged response                             |

---

## Nguyên tắc cốt lõi

- `<UnitOfWorkAbstraction>` là abstraction của Unit of Work và là cách business logic truy cập database.
- Không inject `<DbContext>` trực tiếp vào service, handler, use-case class nếu project đã có repository abstraction.
- Không inject `<UnitOfWorkAbstraction>` vào controller hoặc presentation-layer. Controller chỉ gọi service/use-case.
- Lấy typed repository bằng convention của project, ví dụ:

<UnitOfWorkAbstraction>.Repository<<Entity>>();

- Query chỉ đọc trả về API response nên projection trực tiếp trên `IQueryable`.
- Không load full entity rồi mới map sang response nếu chỉ cần read-only response.
- Dùng no-tracking cho toàn bộ query chỉ đọc.
- Dùng `AnyAsync(...)` để kiểm tra tồn tại, không dùng `CountAsync() > 0`.
- Tất cả thao tác DB dùng async method và forward `CancellationToken`.
- Không `.ToListAsync()` rồi mới filter/sort/search trong C# nếu có thể push xuống database.

---

## Unit of Work Abstraction

Generic shape:

public interface <UnitOfWorkAbstraction>
{
<RepositoryAbstraction<T>> Repository<T>() where T : class;

    bool CanConnect { get; }

    Task BeginTransactionAsync(CancellationToken cancellationToken = default);
    Task CommitTransactionAsync(CancellationToken cancellationToken = default);
    Task RollbackTransactionAsync(CancellationToken cancellationToken = default);

}

Inject trong service/use-case class:

public class <Entity>Service : I<Entity>Service
{
private readonly <UnitOfWorkAbstraction> unitOfWork;
private readonly <MappingLibrary> mapper;

    public <Entity>Service(
        <UnitOfWorkAbstraction> unitOfWork,
        <MappingLibrary> mapper)
    {
        this.unitOfWork = unitOfWork;
        this.mapper = mapper;
    }

}

Nếu project convention đặt tên field là `repositoryWrapper`, có thể dùng tên đó. Guideline chung không nên hard-code tên field cụ thể.

---

## Repository Abstraction

Generic shape:

public interface <RepositoryAbstraction<T>>
where T : class
{
// Write
Task<T> AddAsync(T entity, CancellationToken cancellationToken = default);
Task<IEnumerable<T>> AddRangeAsync(IEnumerable<T> entities, CancellationToken cancellationToken = default);
Task UpdateAsync(T entity, CancellationToken cancellationToken = default);
Task UpdateRangeAsync(IEnumerable<T> entities, CancellationToken cancellationToken = default);
Task DeleteAsync(T entity, CancellationToken cancellationToken = default);
Task DeleteRangeAsync(IEnumerable<T> entities, CancellationToken cancellationToken = default);

    // Read — returns composable IQueryable
    IQueryable<T> Find(
        Expression<Func<T, bool>>? expression = default,
        bool isAsNoTracking = false);

    // Lookups
    Task<T?> GetByIdAsync<TId>(TId id, CancellationToken cancellationToken = default);
    Task<int> CountAsync(Expression<Func<T, bool>>? expression = default, CancellationToken cancellationToken = default);
    Task<bool> AnyAsync(Expression<Func<T, bool>>? expression = default, CancellationToken cancellationToken = default);

    // Raw SQL — use sparingly
    Task<IEnumerable<T>> FromSqlRaw(object[] parameters, string sqlQuery);
    Task<int> ExecuteSqlRawAsync(object[] parameters, string sqlQuery);

}

---

## Query Patterns

### Read-only response query

Ưu tiên projection trực tiếp từ `IQueryable`.

Generic:

<EntityResponse> result = await unitOfWork.Repository<<Entity>>()
.Find(x => x.Id == entityId, isAsNoTracking: true)
.<ProjectionMethod><<EntityResponse>>(<MappingConfiguration>)
.FirstOrDefaultAsync(cancellationToken)
?? throw new <NotFoundException>(<MessageProvider>.NotFound());

Ví dụ nếu project dùng AutoMapper:

<EntityResponse> result = await unitOfWork.Repository<<Entity>>()
.Find(x => x.Id == entityId, isAsNoTracking: true)
.ProjectTo<<EntityResponse>>(mapper.ConfigurationProvider)
.FirstOrDefaultAsync(cancellationToken)
?? throw new <NotFoundException>(<MessageProvider>.NotFound());

Ví dụ nếu project dùng manual projection:

<EntityResponse> result = await unitOfWork.Repository<<Entity>>()
.Find(x => x.Id == entityId, isAsNoTracking: true)
.Select(entity => new <EntityResponse>
{
Id = entity.Id,
Name = entity.Name
})
.FirstOrDefaultAsync(cancellationToken)
?? throw new <NotFoundException>(<MessageProvider>.NotFound());

### Tránh load entity rồi mới map response

// BAD — load full entity rồi map ở memory
<Entity>? entity = await unitOfWork.Repository<<Entity>>()
.Find(x => x.Id == entityId)
.FirstOrDefaultAsync(cancellationToken);

return mapper.Map<<EntityResponse>>(entity);

Chỉ dùng cách này nếu cần mutate entity, chạy business rule trên aggregate, hoặc mapping không thể translate xuống query provider.

---

## AsNoTracking Rule

Dùng no-tracking cho query chỉ đọc:

unitOfWork.Repository<<Entity>>()
.Find(isAsNoTracking: true);

Không dùng no-tracking khi entity sẽ được update/delete thông qua change tracking:

<Entity> entity = await unitOfWork.Repository<<Entity>>()
.Find(x => x.Id == entityId)
.FirstOrDefaultAsync(cancellationToken)
?? throw new <NotFoundException>(<MessageProvider>.NotFound());

---

## Existence Check

Dùng `AnyAsync(...)`:

bool exists = await unitOfWork.Repository<<Entity>>()
.AnyAsync(x => x.Code == code, cancellationToken);

Không dùng:

bool exists = await unitOfWork.Repository<<Entity>>()
.CountAsync(x => x.Code == code, cancellationToken) > 0;

`AnyAsync` dừng khi tìm thấy record đầu tiên, phù hợp hơn cho existence check.

---

## Include Rule

Dùng `Include(...)` chỉ khi cần navigation property cho business logic, mutation decision, validation, hoặc delete rule.

```csharp
IEnumerable<<Entity>> entities = await unitOfWork.Repository<<Entity>>()
    .Find(x => request.Ids!.Contains(x.Id))
    .Include(x => x.<NavigationCollection>)
    .ToListAsync(cancellationToken);

if (entities.Any(x => x.<NavigationCollection>!.Count > 0))
{
    throw new <BusinessException>(<MessageProvider>.WasUsed());
}

await unitOfWork.Repository<<Entity>>()
    .DeleteRangeAsync(entities, cancellationToken);
```

Không dùng `Include(...)` chỉ để response có đủ field. Với response projection, để `<ProjectionMethod>` hoặc `Select(...)` generate join cần thiết.

---

## N+1 Read Query Rules

N+1 thường xuất hiện khi load danh sách parent trước, rồi query thêm relation/reference cho từng item trong loop.

Anti-pattern:

```csharp
List<<Entity>> entities = await unitOfWork.Repository<<Entity>>()
    .Find(x => x.IsActive, isAsNoTracking: true)
    .ToListAsync(cancellationToken);

foreach (<Entity> entity in entities)
{
    entity.<ChildItems> = await unitOfWork.Repository<<ChildEntity>>()
        .Find(x => x.<Entity>Id == entity.Id, isAsNoTracking: true)
        .ToListAsync(cancellationToken);
}
```

Hướng xử lý phù hợp tùy tình huống:

- Nếu chỉ cần response read-only: ưu tiên projection trực tiếp sang response.
- Nếu cần relation cho business logic trên một tập nhỏ: có thể `Include(...)` hoặc preload batch child records rồi group trong memory.
- Nếu relation lớn hoặc có nhiều collection: có thể chủ động tách vài query batch rõ ràng để tránh một query khổng lồ.

Rules:

- Không query DB theo từng item trong danh sách nếu có thể gom bằng projection, batch preload, hoặc grouped lookup.
- Không gọi repository từ mapper/profile để bù field còn thiếu.
- Nhiều query không phải lúc nào cũng sai; chấp nhận được nếu đó là chủ đích để tránh cartesian explosion hoặc over-fetch.

---

## Write Operations

### Add

<Entity> entity = mapper.Map<<Entity>>(request);

await unitOfWork.Repository<<Entity>>()
.AddAsync(entity, cancellationToken);

Manual mapping:

<Entity> entity = new <Entity>
{
Name = request.Name
};

await unitOfWork.Repository<<Entity>>()
.AddAsync(entity, cancellationToken);

### Update

<Entity> entity = await unitOfWork.Repository<<Entity>>()
.Find(x => x.Id == entityId)
.FirstOrDefaultAsync(cancellationToken)
?? throw new <NotFoundException>(<MessageProvider>.NotFound());

mapper.Map(request, entity);

await unitOfWork.Repository<<Entity>>()
.UpdateAsync(entity, cancellationToken);

Không tạo entity mới khi update nếu cần preserve tracking/current DB state.

### Delete Many

IEnumerable<<Entity>> entities = await unitOfWork.Repository<<Entity>>()
.Find(x => request.Ids!.Contains(x.Id))
.ToListAsync(cancellationToken);

await unitOfWork.Repository<<Entity>>()
.DeleteRangeAsync(entities, cancellationToken);

---

## Bulk Operations

Với update/delete số lượng lớn, dùng bulk execution nếu provider/ORM hỗ trợ.

await unitOfWork.Repository<<Entity>>()
.Find(x => x.Status == <EntityStatus>.Pending && x.ExpiredAt < DateTimeOffset.UtcNow)
.ExecuteUpdateAsync(
setter => setter.SetProperty(x => x.Status, <EntityStatus>.Expired),
cancellationToken);

await unitOfWork.Repository<<Entity>>()
.Find(x => x.CreatedAt < cutoff)
.ExecuteDeleteAsync(cancellationToken);

Với tập nhỏ đã load entity, dùng `UpdateRangeAsync` hoặc `DeleteRangeAsync`, không loop từng item:

await unitOfWork.Repository<<Entity>>()
.UpdateRangeAsync(entities, cancellationToken);

Tránh:

foreach (<Entity> entity in entities)
{
await unitOfWork.Repository<<Entity>>()
.UpdateAsync(entity, cancellationToken);
}

---

## Transactions

Dùng transaction khi một request có nhiều write operation cần atomic.

await unitOfWork.BeginTransactionAsync(cancellationToken);

try
{
await unitOfWork.Repository<<Entity>>()
.AddAsync(entity, cancellationToken);

    await unitOfWork.Repository<<RelatedEntity>>()
        .AddRangeAsync(relatedEntities, cancellationToken);

    await unitOfWork.CommitTransactionAsync(cancellationToken);

}
catch
{
await unitOfWork.RollbackTransactionAsync(cancellationToken);
throw;
}

Không cần transaction cho single write nếu repository/unit of work đã đảm bảo một lần save/change atomic theo convention.

Không nest transaction. Chỉ dùng một top-level transaction cho một operation.

---

## Filter / Search / Sort / Pagination Pipeline

### Query Request Base

Search request nên dùng hoặc kế thừa `<QueryRequestBase>`.

public class <QueryRequestBase>
{
public Dictionary<string, List<string>?>? Filter { get; set; }
public int PageSize { get; set; } = 20;
public int Current { get; set; } = 1;
public string[]? SearchFields { get; set; }
public string? SearchKeyword { get; set; }
public string? SortQuery { get; set; }
}

### Search without summary

public async Task<<PaginationResponse><<EntityResponse>>> SearchAsync(
<SearchEntityRequest> request,
CancellationToken cancellationToken = default)
{
return await unitOfWork.Repository<<Entity>>()
.Find(x => x.IsActive, isAsNoTracking: true)
.<ProjectionMethod><<EntityResponse>>(<MappingConfiguration>)
.<FilterExtension>(request.Filter)
.<SortExtension>($"{nameof(<EntityResponse>.<DefaultSortField>)} <DefaultSortDirection>", request.SortQuery)
.<SearchExtension>(
request.SearchKeyword,
request.SearchFields,
request.Filter?.Keys.ToArray())
.<PaginationExtension>(request.Current, request.PageSize, cancellationToken);
}

### Search with summary

Tính summary trước khi apply user filters nếu summary cần phản ánh trạng thái tổng quan chưa lọc.

public async Task<<PaginationResponse><<EntityResponse>, <SearchSummaryResponse>>> SearchAsync(
<SearchEntityRequest> request,
CancellationToken cancellationToken = default)
{
IQueryable<<EntityResponse>> query = unitOfWork.Repository<<Entity>>()
.Find(isAsNoTracking: true)
.<ProjectionMethod><<EntityResponse>>(<MappingConfiguration>);

    <SearchSummaryResponse> summary = new()
    {
        Total = query.Count(),
        Active = query.Count(x => x.Status == <EntityStatus>.Active),
        Inactive = query.Count(x => x.Status == <EntityStatus>.Inactive)
    };

    return await query
        .<FilterExtension>(request.Filter)
        .<SortExtension>($"{nameof(<EntityResponse>.<DefaultSortField>)} <DefaultSortDirection>", request.SortQuery)
        .<SearchExtension>(
            request.SearchKeyword,
            request.SearchFields,
            request.Filter?.Keys.ToArray())
        .<PaginationExtension>(request.Current, request.PageSize, summary, cancellationToken);

}

Nếu project yêu cầu async count, dùng `CountAsync(cancellationToken)` thay cho `Count()`.

---

## Filter Operators

Nếu project có filter pipeline tương tự, mô tả operator ở mức generic:

| Operator | Meaning                                        | Example                            |
| -------- | ---------------------------------------------- | ---------------------------------- |
| `$eq`    | Equals                                         | `filter.Status=$eq:Active`         |
| `$null`  | Is null                                        | `filter.DeletedAt=$null`           |
| `$in`    | In list                                        | `filter.Id=$in:a,b,c`              |
| `$gt`    | Greater than                                   | `filter.Amount=$gt:100`            |
| `$lt`    | Less than                                      | `filter.Amount=$lt:100`            |
| `$gte`   | Greater or equal                               | `filter.CreatedAt=$gte:2024-01-01` |
| `$lte`   | Less or equal                                  | `filter.CreatedAt=$lte:2024-12-31` |
| `$btw`   | Between                                        | `filter.Amount=$btw:10,100`        |
| `$ilike` | Contains, case-insensitive nếu provider hỗ trợ | `filter.Name=$ilike:john`          |
| `$sw`    | Starts with                                    | `filter.Code=$sw:ABC`              |
| `$not`   | Negation prefix                                | `filter.Status=$not:$eq:Active`    |

Không hard-code operator nếu project khác không hỗ trợ cùng syntax.

---

## ApplySearch Convention

Generic rules:

- Nếu `SearchFields` null, có thể auto-discover string properties theo convention project.
- Có thể exclude property bằng attribute như `<NotSearchableAttribute>` hoặc serialization ignore attribute.
- Có thể hỗ trợ nested field nếu pipeline cho phép, ví dụ: `"Relatives.Name"`.
- Nên truyền các field đã filter vào `searchFieldExcepts` để tránh double-apply cùng field:

.<SearchExtension>(
request.SearchKeyword,
request.SearchFields,
request.Filter?.Keys.ToArray())

---

## ApplySort Convention

Generic rules:

- Support format: `"FieldName desc"` hoặc `"FieldName"` với ascending mặc định.
- Có thể support nhiều field: `"Name desc,CreatedAt"`.
- Nên append stable tiebreaker cuối cùng, ví dụ `Id descending`, nếu entity có key ổn định.
- Sort mặc định đặt bằng `<DefaultSortField>` + `<DefaultSortDirection>` trong Project Binding Section.

---

## Pagination Response

Generic shape:

<PaginationResponse><T>
<PaginationResponse><T, TMoreInfo>

Page info nên có các field tương đương:

public class PageInfo
{
public int TotalCount { get; set; }
public int PageSize { get; set; }
public int Current { get; set; }
public int TotalPages { get; set; }
public bool HasNext { get; set; }
public bool HasPrevious { get; set; }
}

---

## Pagination Strategy

Không có một chiến lược pagination đúng cho mọi API.

### Offset pagination

Phù hợp khi:

- màn hình CRUD thông thường
- user cần nhảy đến page bất kỳ
- dataset vừa phải

Lưu ý:

- page sâu có thể chậm dần
- nên có sort ổn định và tiebreaker

### Keyset / seek pagination

Phù hợp khi:

- dataset lớn
- timeline/feed/log/history
- chỉ cần next/previous theo cursor

Lưu ý:

- không hợp nếu user cần nhảy trực tiếp tới page bất kỳ
- cần key sắp xếp ổn định

Rules:

- Áp max `PageSize` theo convention project.
- Không để list endpoint mặc định trả unbounded dataset.
- Nếu endpoint có volume lớn, cân nhắc keyset pagination hoặc export/background flow thay vì chỉ tăng `PageSize`.

---

## Query Shape & Slow Query Guardrails

Một query lớn không phải lúc nào cũng tốt hơn nhiều query nhỏ, và ngược lại.

Ưu tiên một query/projection khi:

- shape dữ liệu khá phẳng
- chỉ cần response read-only
- provider translate tốt

Cân nhắc tách nhiều query có chủ đích khi:

- nhiều collection relation dễ gây cartesian explosion
- một query kéo graph quá lớn
- cần preload vài tập dữ liệu rồi join/group trong memory trên tập nhỏ đã giới hạn

Nếu ORM/provider hỗ trợ split query như `AsSplitQuery`, có thể cân nhắc khi load nhiều collection relation và single-query SQL quá nặng. Không coi đó là mặc định cho mọi query.

Nếu project bật lazy loading, phải rất cẩn thận vì N+1 read dễ xuất hiện. Với API/backend thông thường, explicit loading hoặc projection thường dễ kiểm soát hơn.

---

## Concurrency & Conflict Handling

Transaction không thay thế cho optimistic concurrency.

Khi entity có nguy cơ bị nhiều actor cập nhật cùng lúc, project nên cân nhắc một trong các hướng:

- `rowversion` / concurrency token ở DB
- compare-and-swap bằng field version/timestamp
- business lock rõ ràng nếu domain yêu cầu serialize thao tác

Không phải flow nào cũng cần concurrency token. Với immutable record, append-only flow, hoặc domain đã serialize update theo cách khác, giải pháp khác có thể hợp lý hơn.

Rules:

- Không silently overwrite nếu project đã có concurrency contract.
- Nếu dùng concurrency token, service/API phải định nghĩa rõ behavior khi conflict: retry, merge, hay trả lỗi conflict.

---

## Domain Extension Methods on Unit of Work

Thay vì tạo nhiều custom repository subclass, domain-specific query/validation có thể viết thành extension method trên `<UnitOfWorkAbstraction>`.

public static class <Entity>ValidationExtensions
{
public static async Task<bool> Is<Entity>AvailableAsync(
this <UnitOfWorkAbstraction> unitOfWork,
Guid entityId,
CancellationToken cancellationToken = default)
{
return await unitOfWork.Repository<<Entity>>()
.Find(x => x.Id == entityId)
.AnyAsync(<Entity>Expression.IsAvailable, cancellationToken);
}
}

Generic folder convention:

src/Infrastructure/Modules/<Module>/<ValidationExtensionsFolder>/

Hoặc bind lại theo project:

<ProjectRoot>/<ModuleFolder>/<ValidationExtensionsFolder>/

Không hard-code domain như `Coupon`, `Device`, `CouponDevices` trong guideline chung.

---

## Raw SQL Rules

Dùng raw SQL rất hạn chế.

Chỉ dùng khi:

- ORM không translate được query cần thiết.
- Cần gọi stored procedure/function.
- Cần optimize query đặc biệt sau khi đã xác định rõ bottleneck.

Rules:

- Không nối chuỗi input trực tiếp vào SQL.
- Dùng parameter.
- Vẫn forward `CancellationToken` nếu method hỗ trợ.
- Ưu tiên query composable bằng LINQ trước.

---

## Query Observability

Với endpoint nóng hoặc query phức tạp, nên có ít nhất một trong các hướng sau theo stack của project:

- structured logging cho operation quan trọng
- query tagging/tracing nếu stack hỗ trợ
- metrics cho endpoint/query nóng
- profiling ở môi trường phù hợp khi nghi ngờ bottleneck

Rules:

- Không log raw SQL hoặc parameter nhạy cảm bừa bãi.
- Chỉ optimize sâu sau khi đã xác định bottleneck thật.

---

## CancellationToken Rules

Tất cả async DB call phải nhận và forward `CancellationToken`.

public async Task<<EntityResponse>> GetDetailAsync(
Guid entityId,
CancellationToken cancellationToken = default)
{
return await unitOfWork.Repository<<Entity>>()
.Find(x => x.Id == entityId, isAsNoTracking: true)
.<ProjectionMethod><<EntityResponse>>(<MappingConfiguration>)
.FirstOrDefaultAsync(cancellationToken)
?? throw new <NotFoundException>(<MessageProvider>.NotFound());
}

Không drop token:

// BAD
await unitOfWork.Repository<<Entity>>()
.Find(x => x.Id == entityId)
.FirstOrDefaultAsync();

---

## Things to Avoid

| Rule                                                                                                  | Why                                                              |
| ----------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| Hard-code entity như `Device`, `Product`, `Brand`, `Coupon`, `OilChangeSession` trong guideline chung | Làm guideline khó tái sử dụng                                    |
| Hard-code `AutoMapper` hoặc `ProjectTo` nếu guideline dùng cho nhiều project                          | Project có thể dùng Mapster hoặc manual projection               |
| Inject `<UnitOfWorkAbstraction>` vào controller                                                       | DB access thuộc business logic/use-case layer                    |
| Inject `<DbContext>` trực tiếp vào service/use-case                                                   | Phá repository/unit-of-work abstraction                          |
| Load full entity để map read-only response                                                            | Nặng và dễ query thừa dữ liệu                                    |
| Dùng `CountAsync() > 0` để check tồn tại                                                              | `AnyAsync(...)` hiệu quả hơn                                     |
| Loop update/delete từng entity                                                                        | Dùng `UpdateRangeAsync`, `DeleteRangeAsync`, hoặc bulk execution |
| `.ToListAsync()` rồi mới filter/sort/search trong C#                                                  | Phải push predicate xuống database                               |
| Dùng `Include(...)` chỉ để response projection có field                                               | Projection method tự sinh join cần thiết                         |
| Quên no-tracking cho query chỉ đọc                                                                    | Tracking gây overhead không cần thiết                            |
| Quên forward `CancellationToken`                                                                      | Request cancellation không propagate                             |
| Tính summary sau user filters khi summary cần tổng quan unfiltered                                    | Summary sẽ sai ý nghĩa                                           |
| Tự mở nested transaction                                                                              | Dễ lỗi transaction hoặc rollback sai scope                       |
| Query child/reference trong loop parent mà không có lý do rõ                                         | Dễ tạo N+1 read query và nhiều round-trip                        |
| Tăng `PageSize` vô hạn để né bài toán pagination                                                     | Dễ gây query chậm và bùng memory                                 |
