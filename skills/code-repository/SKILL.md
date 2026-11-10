---
name: code-repository
description: "Guide Repository and Unit of Work patterns, projections, queries, transactions, pagination, and transactional audit boundaries."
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
- Không `.ToListAsync()` rồi mới filter/sort/search trong bộ nhớ C# nếu có thể đẩy xuống DB.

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

### Ranh Giới Aggregate Root & Quy Tắc Giới Hạn JOIN (Max 2-3 Joins)
- **Học từ bài học thực tế (như hệ thống đổi quà/loyalty bị nghẽn do JOIN 7-8 bảng)**:
  - Một truy vấn nghiệp vụ hoặc giao dịch đọc của màn hình người dùng **không được phép JOIN vượt quá 3 bảng**.
  - Nếu cần thông tin tham chiếu tĩnh (Tên quà, Danh mục, Nhãn hiệu), ưu tiên lấy từ trường đã được phi chuẩn hóa (Denormalized snapshot) hoặc lấy qua Cache Redis.
  - Tách truy vấn lớn thành các phần độc lập nếu các khối dữ liệu thuộc các Aggregate Root khác nhau.

---

## Derived & Computed Data: Realtime Projection vs Persisted Column

Khi một thông số có thể tính toán từ các cột khác trong database, áp dụng ma trận sau:

### 1. Tính Realtime On-The-Fly (Không Lưu Cột Vào DB)
- **Khi nào áp dụng**:
  - Thông số chỉ dùng để hiển thị trên UI hoặc response API.
  - Phụ thuộc vào thời gian thực biến động (như `Age = UtcNow - BirthDate`, `IsExpired`).
  - Công thức tính đơn giản trên dòng (như `LineTotal = UnitPrice * Quantity`).
- **Cách thực hiện**: Đẩy phép tính vào Projection `Select` hoặc AutoMapper DTO, giữ schema DB ở chuẩn 3NF:
  ```csharp
  // Tính trực tiếp tại SELECT SQL, không sinh cột dư thừa trong DB
  IQueryable<InvoiceResponse> query = unitOfWork.Repository<Invoice>()
      .Find(isAsNoTracking: true)
      .Select(x => new InvoiceResponse
      {
          Id = x.Id,
          SubTotal = x.SubTotal,
          Discount = x.Discount,
          TotalPayable = x.SubTotal - x.Discount
      });
  ```

### 2. Bắt Buộc Lưu Cứng (Persisted / Materialized Snapshot)
- **Khi nào áp dụng**:
  - **Cần Filter / Sort / Pagination**: Cần lọc `WHERE TotalPayable > 1000` hoặc sắp xếp trên DB.
  - **Bảo toàn Audit Snapshot**: Đơn hàng, hóa đơn tài chính phải lưu cứng giá trị tại thời điểm chốt. Nếu công thức hoặc giá sau này đổi, hóa đơn cũ không được phép nhảy lại số tiền.
  - **Chi phí Aggregation nặng**: Tính tổng từ hàng ngàn bản ghi con (như điểm tích lũy, số dư ví).
- **Cách thực hiện**: Lưu cứng cột trong Entity kèm transaction boundary, hoặc dùng EF Core Computed Column `HasComputedColumnSql(..., stored: true)`.

---

## Write Operations & Bulk Execution

```csharp
// Thêm mới
Entity entity = mapper.Map<Entity>(request);
await unitOfWork.Repository<Entity>().AddAsync(entity, ct);

// Cập nhật một bản ghi (giữ nguyên tracking instance)
Entity entity = await unitOfWork.Repository<Entity>()
    .Find(x => x.Id == id)
    .FirstOrDefaultAsync(ct) ?? throw new NotFoundException();
mapper.Map(request, entity);
await unitOfWork.Repository<Entity>().UpdateAsync(entity, ct);

// Xóa hàng loạt
var entities = await unitOfWork.Repository<Entity>()
    .Find(x => ids.Contains(x.Id)).ToListAsync(ct);
await unitOfWork.Repository<Entity>().DeleteRangeAsync(entities, ct);

// Xử lý hàng loạt (Bulk Execution)
await unitOfWork.Repository<Entity>()
    .Find(x => x.Status == EntityStatus.Pending && x.ExpiredAt < DateTime.UtcNow)
    .ExecuteUpdateAsync(s => s.SetProperty(x => x.Status, EntityStatus.Expired), ct);

await unitOfWork.Repository<Entity>()
    .Find(x => x.CreatedAt < cutoff)
    .ExecuteDeleteAsync(ct);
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

## 3. Quy Tắc Vòng Đời Transaction (Transaction Lifecycle Rule)

### Cạm bẫy thực chiến:
- Lớp `RepositoryBase<T>` trong một số codebase đã tự động gọi `SaveChangesAsync()` mỗi khi hàm `UpdateAsync()` hoặc `AddAsync()` kết thúc.
- Lập trình viên theo thói quen "cẩn thận quá mức" tiện tay gọi thêm `await unitOfWork.CommitTransactionAsync(ct)`. Nhưng vì trước đó **hoàn toàn không có lệnh `BeginTransactionAsync()`**, Database Driver (như Npgsql/PostgreSQL) lập tức ném exception: `The connection does not have any active transactions`, dẫn tới lỗi HTTP 500 nghiêm trọng trên Production.
- Unit test dùng Mock/In-Memory database thường không mô phỏng chặt chẽ trạng thái connection thật nên test vẫn xanh nhưng lên server thật thì sập.

### Quy chuẩn bắt buộc:
1. **Chỉ Commit khi có Begin tường minh**: Tuyệt đối không gọi `CommitTransactionAsync()` hoặc `RollbackTransactionAsync()` nếu trong cùng phạm vi hàm không có lệnh `BeginTransactionAsync()` tường minh.
2. **Thao tác đơn lẻ không tự mở Transaction**: Với các hàm sửa/thêm 1 bản ghi đơn lẻ (`SetStatusAsync`, `UpdateProfileAsync`), tin tưởng vào cơ chế tự động lưu của Repository hoặc gọi `SaveChangesAsync()`. Không tự ý bọc thêm transaction nếu không có nhiều bảng cần đảm bảo nguyên tử (Atomicity).

```csharp
// ❌ SAI: Tiện tay gọi CommitTransactionAsync khi không có BeginTransaction
public async Task SetNewsletterEnabledAsync(Guid id, bool enabled, CancellationToken ct)
{
    var device = await unitOfWork.Repository<Device>().Find(x => x.Id == id).FirstOrDefaultAsync(ct);
    device.IsNewsletterEnabled = enabled;
    await unitOfWork.Repository<Device>().UpdateAsync(device, ct); // Đã tự SaveChanges ngầm
    await unitOfWork.CommitTransactionAsync(ct); // CRASH: The connection does not have any active transactions!
}

// ✅ ĐÚNG: Thao tác đơn lẻ, cập nhật trực tiếp qua Repository
public async Task SetNewsletterEnabledAsync(Guid id, bool enabled, CancellationToken ct)
{
    var device = await unitOfWork.Repository<Device>().Find(x => x.Id == id).FirstOrDefaultAsync(ct)
        ?? throw new HttpCustomException(StatusCodes.Status404NotFound, "Thiết bị không tồn tại");
    device.IsNewsletterEnabled = enabled;
    await unitOfWork.Repository<Device>().UpdateAsync(device, ct);
}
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

### Search with Summary
Nếu cần tính summary tổng quan chưa lọc, tính summary trên `query` trước khi áp dụng `ApplyFilter`:
```csharp
var summary = new SearchSummaryResponse
{
    Total = await query.CountAsync(ct),
    Active = await query.CountAsync(x => x.Status == EntityStatus.Active, ct)
};
```

---

## Bảng Toán Tử Lọc (Filter Operators Guide)

| Operator | Ý nghĩa | Ví dụ áp dụng |
|---|---|---|
| `$eq` | Bằng chính xác | `filter.Status=$eq:Active` |
| `$null` | Trường null hoặc rỗng | `filter.DeletedAt=$null` |
| `$in` | Nằm trong danh sách | `filter.Id=$in:a,b,c` |
| `$gt` / `$gte` | Lớn hơn / Lớn hơn hoặc bằng | `filter.Amount=$gte:100` |
| `$lt` / `$lte` | Nhỏ hơn / Nhỏ hơn hoặc bằng | `filter.Amount=$lte:500` |
| `$btw` | Nằm trong khoảng [A, B] | `filter.CreatedAt=$btw:2026-01-01,2026-12-31` |
| `$ilike` | Tìm kiếm mờ không phân biệt hoa thường | `filter.Name=$ilike:heineken` |
| `$sw` | Bắt đầu bằng | `filter.Code=$sw:VOUCHER` |
| `$not` | Phủ định toán tử | `filter.Status=$not:$eq:Active` |

---

## ApplySearch & ApplySort Conventions

1. **ApplySearch**:
   - Nếu `SearchFields` null, auto-discover các trường string theo convention.
   - Luôn truyền `request.Filter?.Keys.ToArray()` vào tham số loại trừ để tránh áp dụng trùng lặp điều kiện.
2. **ApplySort**:
   - Hỗ trợ format `"FieldName desc"` hoặc `"FieldName asc"`.
   - Luôn thêm tie-breaker `.ThenBy(x => x.Id)` để kết quả phân trang không bị tráo đổi bản ghi.

---

## Chiến Lược Phân Trang (Pagination Strategy)

1. **Offset Pagination (`Skip`/`Take`)**:
   - Phù hợp với màn hình CMS/Admin thông thường cần nhảy trang bất kỳ.
   - Hạn chế: Query chậm ở các trang quá sâu (`Offset > 50.000`). Bắt buộc áp đặt trần `PageSize` tối đa (ví dụ 100).
2. **Keyset / Seek Pagination (`Cursor-based`) Cho Tải Cao & Đồng Bộ Dữ Liệu**:
   - Phù hợp cho Feed, Timeline, Lịch sử giao dịch hoặc Đồng bộ dữ liệu khối lượng lớn (Bulk Sync / Scheduled Jobs).
   - **Cơ chế truy vấn**: `WHERE Id > @lastSeenCursorId ORDER BY Id ASC TAKE @pageSize`.
   - **4 Chốt An Toàn Bắt Buộc Khi Dùng Cursor**:
     1. *Chốt Chống Lặp Vô Hạn (Anti-Stall Guard)*: Nguồn dữ liệu trả `HasMore = true` nhưng `NextCursorId <= CurrentCursor`. Phải ngắt vòng lặp ngay lập tức, tránh job chạy vô tận làm treo worker.
     2. *Bảo Toàn Tiến Trình (Forward Progress Invariant)*: Nếu có bản ghi lỗi, ghi log riêng và vẫn tiến con trỏ. Tránh việc một bản ghi lỗi làm nghẽn toàn bộ tiến trình.
     3. *Trần Số Lô Mỗi Lượt Chạy (Run Budget)*: Giới hạn tối đa số trang (ví dụ 50 trang) mỗi lần thực thi. Chạm trần thì lưu con trỏ và kết thúc lượt chạy.
     4. *Hàng Rào Khóa Đồng Thời (Concurrency Barrier)*: Đặt khóa `[DisableConcurrentExecution(timeoutInSeconds: 0)]` trên Interface Job để hủy lượt chạy trùng.

---

## Guardrails Cho Query Phức Tạp & Tránh Chậm Trễ

1. **Cartesian Explosion**:
   - Khi load nhiều collection con, tránh dùng nhiều `Include(...)` trong một câu lệnh query lớn. Cân nhắc tách query hoặc dùng `AsSplitQuery()`.
2. **Lazy Loading**:
   - Tránh bật Lazy Loading ngầm vì rất dễ gây bão N+1 query. Ưu tiên Explicit Loading hoặc Projection.
3. **Raw SQL Guardrails**:
   - Chỉ dùng Raw SQL khi ORM không translate được hoặc cần tối ưu đặc biệt.
   - Bắt buộc dùng tham số (`FromSqlInterpolated` hoặc parameters), tuyệt đối không nối chuỗi input trực tiếp.

---

## Domain Extension Methods On Unit Of Work

Thay vì tạo hàng loạt custom repository con rải rác, mở rộng domain query qua Extension Method:

```csharp
public static class CustomerRepositoryExtensions
{
    public static async Task<bool> IsCustomerActiveAsync(
        this IRepositoryWrapper unitOfWork, Guid customerId, CancellationToken ct = default)
    {
        return await unitOfWork.Repository<Customer>()
            .Find(x => x.Id == customerId && x.Status == CustomerStatus.Active)
            .AnyAsync(ct);
    }
}
```

---

## Things to Avoid

| Rule | Why |
|---|---|
| Inject DbContext trực tiếp vào service | Phá vỡ trừu tượng Unit of Work |
| Ghi State Audit hoặc Outbox sau khi đã commit transaction | Gây mất log nếu server crash hoặc đứt mạng |
| Load full entity để map read-only response | Lãng phí RAM và kéo thừa cột từ DB |
| Dùng `CountAsync() > 0` thay cho `AnyAsync()` | Tốn chi phí đếm toàn bộ bảng thay vì dừng ở bản ghi đầu |
| Lặp update/delete từng item trong vòng for | Gây ra bão roundtrip mạng xuống database |
| Phân trang thiếu tie-breaker `.ThenBy(x => x.Id)` | Dữ liệu bị lặp hoặc mất bản ghi giữa các trang |
| Dùng `Include` chỉ để DTO có field khi dùng `ProjectTo` | AutoMapper tự sinh SQL JOIN tối ưu |
| Nối chuỗi trong Raw SQL | Lỗ hổng bảo mật nghiêm trọng SQL Injection |
| Quên truyền `CancellationToken` xuống repository | Làm rò rỉ tài nguyên DB khi client ngắt kết nối |
| Tăng PageSize vô hạn để né bài toán pagination | Bùng nổ RAM và làm nghẽn I/O database |

---

## Done when:
- Các thao tác truy cập cơ sở dữ liệu qua Repository/UnitOfWork tuân thủ đúng projection, no-tracking và async cancellation.
- Mọi thao tác ghi audit nghiệp vụ và outbox đều nằm gọn trong ranh giới Transaction của nghiệp vụ chính.
- Pipeline phân trang có đầy đủ tie-breaker, filter operators chuẩn và xử lý an toàn query phức tạp.

## Next step:
- Kiểm tra tính toàn vẹn của dữ liệu bằng unit test hoặc integration test với rollback giả lập.
