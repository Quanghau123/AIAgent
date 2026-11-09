---
name: code-repository
description: "Guide Repository and Unit of Work patterns, projections, queries, transactions, and pagination."
---

# Pattern Repository / Unit of Work

> Nếu repo có `Infrastructure/Facades` hoặc shared infrastructure tương tự, đọc thêm `skills/ops-facade-reuse/SKILL.md` trước khi implement để ưu tiên `IRepositoryWrapper`, `IRepositoryBase<T>`, query extensions và transaction wrapper có sẵn.

## Project Binding Section

| Placeholder | Project-specific value |
|---|---|
| `<UnitOfWorkAbstraction>` | Unit of Work abstraction, ví dụ: `IRepositoryWrapper` |
| `<RepositoryAbstraction<TEntity>>` | Typed repository abstraction, ví dụ: `IRepositoryBase<TEntity>` |
| `<DbContext>` | DbContext chính nếu cần reference ở Infrastructure |
| `<Entity>` | Entity đang thao tác |
| `<EntityResponse>` | Response DTO của entity |
| `<QueryRequestBase>` | Base request cho filter/search/sort/pagination, ví dụ: `QueryContainer` |
| `<PaginationResponse>` | Response phân trang chuẩn của project |

---

## Nguyên tắc cốt lõi

- `<UnitOfWorkAbstraction>` là abstraction của Unit of Work và là cách business logic truy cập database.
- Không inject `<DbContext>` trực tiếp vào service, handler nếu project đã có repository abstraction.
- Không inject `<UnitOfWorkAbstraction>` vào controller. Controller chỉ gọi service qua interface.
- Query chỉ đọc trả về API response bắt buộc projection trực tiếp trên `IQueryable` bằng `.ProjectTo` hoặc `.Select`.
- Không load full entity rồi mới map sang response nếu chỉ cần read-only response.
- Dùng `isAsNoTracking: true` cho toàn bộ query chỉ đọc để tối ưu bộ nhớ.
- Dùng `AnyAsync(...)` để kiểm tra tồn tại, tuyệt đối không dùng `CountAsync() > 0`.
- Tất cả thao tác DB dùng async method và forward `CancellationToken`.

---

## Unit of Work & Repository Abstraction

```csharp
public interface IRepositoryWrapper
{
    IRepositoryBase<T> Repository<T>() where T : class;
    Task BeginTransactionAsync(CancellationToken cancellationToken = default);
    Task CommitTransactionAsync(CancellationToken cancellationToken = default);
    Task RollbackTransactionAsync(CancellationToken cancellationToken = default);
}

public interface IRepositoryBase<T> where T : class
{
    Task<T> AddAsync(T entity, CancellationToken ct = default);
    Task AddRangeAsync(IEnumerable<T> entities, CancellationToken ct = default);
    Task UpdateAsync(T entity, CancellationToken ct = default);
    Task UpdateRangeAsync(IEnumerable<T> entities, CancellationToken ct = default);
    Task DeleteAsync(T entity, CancellationToken ct = default);
    Task DeleteRangeAsync(IEnumerable<T> entities, CancellationToken ct = default);
    IQueryable<T> Find(Expression<Func<T, bool>>? expression = default, bool isAsNoTracking = false);
    Task<bool> AnyAsync(Expression<Func<T, bool>>? expression = default, CancellationToken ct = default);
}
```

---

## Query Patterns & Projection

Ưu tiên projection trực tiếp từ `IQueryable` để Database chỉ Select các cột cần thiết:

```csharp
public async Task<EntityResponse> GetDetailAsync(Guid id, CancellationToken ct)
{
    return await unitOfWork.Repository<Entity>()
        .Find(x => x.Id == id, isAsNoTracking: true)
        .ProjectTo<EntityResponse>(mapper.ConfigurationProvider)
        .FirstOrDefaultAsync(ct)
        ?? throw new NotFoundException(Messages<Entity>.NotFound());
}
```

### Include Rule & Tránh N+1 Query
- Chỉ dùng `Include(...)` khi cần quan hệ để thực thi business rule, validate hoặc mutation.
- Tuyệt đối không dùng `Include(...)` chỉ để DTO có đủ field khi đã dùng `ProjectTo`.
- Không lặp qua danh sách để query từng item con (N+1 read). Dùng projection hoặc gom nhóm theo batch.

---

## Write Operations & Bulk Execution

```csharp
// Thêm mới
Entity entity = mapper.Map<Entity>(request);
await unitOfWork.Repository<Entity>().AddAsync(entity, ct);

// Cập nhật một bản ghi
Entity entity = await unitOfWork.Repository<Entity>()
    .Find(x => x.Id == id)
    .FirstOrDefaultAsync(ct) ?? throw new NotFoundException();
mapper.Map(request, entity);
await unitOfWork.Repository<Entity>().UpdateAsync(entity, ct);

// Xử lý hàng loạt (Bulk Execution)
await unitOfWork.Repository<Entity>()
    .Find(x => x.Status == EntityStatus.Pending && x.ExpiredAt < DateTime.UtcNow)
    .ExecuteUpdateAsync(s => s.SetProperty(x => x.Status, EntityStatus.Expired), ct);
```

---

## Filter, Search, Sort & Stable Pagination

```csharp
public async Task<PaginationResponse<EntityResponse>> SearchAsync(
    QueryContainer request, CancellationToken ct)
{
    IQueryable<EntityResponse> query = unitOfWork.Repository<Entity>()
        .Find(isAsNoTracking: true)
        .ProjectTo<EntityResponse>(mapper.ConfigurationProvider);

    if (request.Filter is { Count: > 0 }) query = query.ApplyFilter(request.Filter);
    if (!string.IsNullOrWhiteSpace(request.SearchKeyword))
    {
        query = query.ApplySearch(request.SearchKeyword, request.SearchFields, request.Filter?.Keys.ToArray());
    }

    // Luôn thêm Id làm tie-breaker ổn định cho phân trang
    query = string.IsNullOrWhiteSpace(request.SortQuery)
        ? query.OrderByDescending(x => x.CreatedAt).ThenByDescending(x => x.Id)
        : query.ApplySort($"{nameof(EntityResponse.CreatedAt)} desc", request.SortQuery);

    return await query.ToPagedListAsync(request.Current, request.PageSize, cancellationToken: ct);
}
```

---

## Transactional Audit & Outbox Boundary

Khi một nghiệp vụ làm thay đổi trạng thái quan trọng (trừ điểm, đổi quà, thanh toán), việc ghi nhận lịch sử hoạt động và Outbox phải tuân thủ nghiêm ngặt ranh giới giao dịch:

### 1. State Mutation Audit & Outbox (BẮT BUỘC trong Transaction):
- Các bản ghi `OperationHistory`, `OutboxActivity` phải được thêm vào Unit of Work TRƯỚC KHI gọi `CommitTransactionAsync()`.
- Nếu nghiệp vụ chính thất bại, toàn bộ audit và outbox tự động rollback, không để lại log rác.

```csharp
await unitOfWork.BeginTransactionAsync(ct);
try
{
    await SaveCompletedRedemptionAsync(cart, result, ct);
    // BẮT BUỘC: Ghi operation history và outbox TRONG transaction boundary
    await RecordRedemptionOperationAsync(cart, result.TransactionId, points, ct);
    
    await unitOfWork.CommitTransactionAsync(ct);
}
catch
{
    await unitOfWork.RollbackTransactionAsync(ct);
    throw;
}
```

### 2. Security & Failure Audit (GHI NGOÀI Transaction):
- Các sự kiện cảnh báo an ninh, brute-force đăng nhập, hoặc request bị từ chối do phân quyền phải ghi nhận độc lập ngoài transaction nghiệp vụ để lưu lại bằng chứng.

---

## Things to Avoid

| Rule | Why |
| --- | --- |
| Inject DbContext trực tiếp vào service | Phá vỡ trừu tượng Unit of Work |
| Ghi State Audit hoặc Outbox sau khi đã commit transaction | Gây mất log nếu server crash hoặc đứt mạng |
| Load full entity để map read-only response | Lãng phí RAM và kéo thừa cột từ DB |
| Dùng `CountAsync() > 0` thay cho `AnyAsync()` | Tốn chi phí đếm toàn bộ bảng thay vì dừng ở bản ghi đầu |
| Lặp update/delete từng item trong vòng for | Gây ra bão roundtrip mạng xuống database |
| Phân trang thiếu tie-breaker `.ThenBy(x => x.Id)` | Dữ liệu bị lặp hoặc mất bản ghi giữa các trang |
| Dùng `Include` chỉ để DTO có field khi dùng `ProjectTo` | AutoMapper tự sinh SQL JOIN tối ưu |
| Quên truyền `CancellationToken` xuống repository | Làm rò rỉ tài nguyên DB khi client ngắt kết nối |

## Done when:
- Các thao tác truy cập cơ sở dữ liệu qua Repository/UnitOfWork tuân thủ đúng projection, no-tracking và async cancellation.
- Mọi thao tác ghi audit nghiệp vụ và outbox đều nằm gọn trong ranh giới Transaction của nghiệp vụ chính.

## Next step:
- Kiểm tra tính toàn vẹn của dữ liệu bằng unit test hoặc integration test với rollback giả lập.
