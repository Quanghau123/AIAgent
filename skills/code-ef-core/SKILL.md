---
name: code-ef-core
description: "Guide EF Core DbContext, entities, configuration, relationships, migrations, and schema conventions."
---

# EF Core 6+

## Project Binding Section

> Section này bind convention riêng của từng project.
> Khi áp dụng sang project khác, chỉ thay phần binding này, không sửa core pattern.

| Placeholder | Project-specific value |
|---|---|
| `<DbContext>` | DbContext chính, ví dụ: `ApplicationDbContext` |
| `<BaseEntity>` | Base entity class của project |
| `<Entity>` | Entity đang cấu hình |
| `<ParentEntity>` | Entity cha trong quan hệ |
| `<ChildEntity>` | Entity con trong quan hệ |
| `<JoinEntity>` | Entity trung gian many-to-many có payload hoặc composite key |
| `<EntityConfiguration>` | Class `IEntityTypeConfiguration<T>` của entity |
| `<Provider>` | DB provider, ví dụ: PostgreSQL, SQL Server, MySQL |
| `<CaseInsensitiveTextType>` | Kiểu text không phân biệt hoa thường nếu provider hỗ trợ, ví dụ: `citext` |
| `<JsonColumnType>` | Kiểu JSON column nếu provider hỗ trợ, ví dụ: `jsonb`, `nvarchar(max)` |
| `<TableNamingConvention>` | Quy tắc đặt tên bảng, ví dụ: snake_case, PascalCase |
| `<PrimaryKeyConvention>` | Quy tắc cấu hình PK/base entity |
| `<RepositoryAbstraction>` | Abstraction truy cập DB, ví dụ: `IRepositoryWrapper` |
| `<DateTimeOffsetConvention>` | Converter DateTimeOffset nếu project có global convention |
| `<ConfigurationExtension>` | Extension helper riêng của project, ví dụ: `UnderscoreTable`, `HasBaseEntity`, `HasCode` |

---

## Nguyên tắc cốt lõi

- Mọi cấu hình table, column, index, relationship của entity nằm trong `IEntityTypeConfiguration<T>` riêng.
- Không cấu hình entity inline trực tiếp trong `OnModelCreating`, trừ global conventions hoặc provider-level setup.
- Tất cả domain entity kế thừa `<BaseEntity>` nếu project có base entity convention.
- Global converter như `DateTimeOffset` nên cấu hình tập trung ở DbContext convention, không convert thủ công rải rác trong service.
- Tất cả `IEntityTypeConfiguration<T>` nên được auto-register bằng `ApplyConfigurationsFromAssembly`.
- Foreign key phải có navigation property ở cả hai phía nếu project convention yêu cầu relationship đầy đủ.
- Không thay đổi cấu trúc database khi chưa được user xác nhận rõ ràng.
- Không tự chạy migration.
- Truy cập DB đi qua `<RepositoryAbstraction>` theo convention của project.

---

## DbContext Configuration

public class <DbContext> : DbContext
{
    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.ApplyConfigurationsFromAssembly(typeof(<DbContext>).Assembly);

        // Provider-specific setup, nếu project cần
        // modelBuilder.<ProviderSpecificSetup>();
    }

    protected override void ConfigureConventions(ModelConfigurationBuilder configurationBuilder)
    {
        // Global conventions, nếu project có
        // configurationBuilder
        //     .Properties<DateTimeOffset>()
        //     .HaveConversion<<DateTimeOffsetConvention>>();
    }
}

### Provider-specific setup

Không hard-code provider như PostgreSQL, SQL Server, MySQL trong guideline chung. Đưa các setup này vào Project Binding Section.

Ví dụ với PostgreSQL:

modelBuilder.HasPostgresExtension("<CaseInsensitiveTextType>");

Ví dụ với project không dùng provider feature đặc biệt:

// No provider-specific setup required.

---

## Entity Definition

Tất cả entity nên theo base entity convention của project:

public class <Entity> : <BaseEntity>
{
    public string Name { get; set; } = default!;

    public Guid <ParentEntity>Id { get; set; }
    public <ParentEntity>? <ParentEntity> { get; set; }
}

Entity phía inverse cũng phải có navigation collection nếu project yêu cầu FK hai chiều:

public class <ParentEntity> : <BaseEntity>
{
    public ICollection<<Entity>>? <Entity>Items { get; set; }
}

Không hard-code domain cụ thể như `Device`, `Voucher`, `PaymentTransaction`, `OilChangeSession` trong guideline chung. Những tên này phải nằm ở Project Binding Section hoặc ví dụ minh họa riêng.

---

## IEntityTypeConfiguration Structure

Mỗi entity có một configuration class riêng:

public class <Entity>Configuration : IEntityTypeConfiguration<<Entity>>
{
    public void Configure(EntityTypeBuilder<<Entity>> builder)
    {
        builder.<TableNamingConvention>();
        builder.<PrimaryKeyConvention>();

        builder.Property(x => x.Status)
            .HasDefaultValue(<DefaultStatus>);

        builder.HasIndex(x => x.<IndexedProperty>);

        builder.HasIndex(x => new
        {
            x.<FirstProperty>,
            x.<SecondProperty>
        }).IsUnique();

        builder
            .HasOne(x => x.<ParentEntity>)
            .WithMany(x => x.<Entity>Items)
            .HasForeignKey(x => x.<ParentEntity>Id)
            .OnDelete(DeleteBehavior.Restrict);
    }
}

Nếu project không có helper extension như `UnderscoreTable()` hoặc `HasBaseEntity()`, dùng EF Core native API:

builder.ToTable("<table_name>");
builder.HasKey(x => x.Id);

---

## Index Strategy

Index không có một mẫu cố định cho mọi bảng. Chọn theo access pattern thực tế.

Phù hợp thêm index khi field thường được dùng để:

- lookup theo khóa nghiệp vụ
- filter thường xuyên
- sort thường xuyên
- enforce uniqueness
- join theo FK ở bảng lớn

Rules:

- Không thêm index chỉ vì “có thể sau này sẽ cần”.
- Với filter/sort hay đi cùng nhau, cân nhắc composite index thay vì nhiều single-column index.
- Với write-heavy table, index thừa có thể làm insert/update chậm hơn.
- Thiết kế index nên bám vào query thực tế của service/API, không tách rời khỏi access pattern.

---

## Helper Extensions

Nếu project có helper extension cho configuration, mô tả chúng trong Project Binding Section thay vì hard-code.

Ví dụ generic:

| Extension                             | Responsibility                                     |
| ------------------------------------- | -------------------------------------------------- |
| `<TableNamingConvention>()`           | Apply table naming convention                      |
| `<PrimaryKeyConvention>()`            | Configure primary key/base entity fields           |
| `<CodeConvention>()`                  | Configure code property, uniqueness, required rule |
| `<CaseInsensitiveUniqueConvention>()` | Configure case-insensitive unique string property  |

Ví dụ project PostgreSQL có `citext`:

builder.<CodeConvention>();
builder.<CaseInsensitiveUniqueConvention>(x => x.Email);

Rule:

* Nếu extension đã tạo index/column type, không tạo lại thủ công.
* Nếu provider không hỗ trợ case-insensitive column type, thay bằng convention phù hợp như normalized column, collation, hoặc unique index theo provider.

---

## Relationship Patterns

### One-to-Many

builder
    .HasOne(x => x.<ParentEntity>)
    .WithMany(x => x.<ChildEntity>Items)
    .HasForeignKey(x => x.<ParentEntity>Id)
    .OnDelete(DeleteBehavior.Restrict);

### One-to-One

builder
    .HasOne(x => x.<RelatedEntity>)
    .WithOne(x => x.<InverseNavigation>)
    .HasForeignKey<<Entity>>(x => x.<RelatedEntity>Id)
    .OnDelete(DeleteBehavior.Restrict);

### Many-to-Many via Join Entity

Dùng join entity khi cần payload, audit field, status, hoặc composite uniqueness.

public class <JoinEntity> : <BaseEntity>
{
    public Guid <LeftEntity>Id { get; set; }
    public <LeftEntity>? <LeftEntity> { get; set; }

    public Guid <RightEntity>Id { get; set; }
    public <RightEntity>? <RightEntity> { get; set; }

    // Extra payload fields nếu có
    public <PayloadType> <PayloadProperty> { get; set; }
}

Configuration:

builder
    .HasOne(x => x.<LeftEntity>)
    .WithMany(x => x.<JoinEntity>Items)
    .HasForeignKey(x => x.<LeftEntity>Id)
    .OnDelete(DeleteBehavior.Cascade);

builder
    .HasOne(x => x.<RightEntity>)
    .WithMany(x => x.<JoinEntity>Items)
    .HasForeignKey(x => x.<RightEntity>Id)
    .OnDelete(DeleteBehavior.Cascade);

builder
    .HasIndex(x => new
    {
        x.<LeftEntity>Id,
        x.<RightEntity>Id
    })
    .IsUnique();

---

## Creating Aggregate Root With Join Entities

Khi tạo aggregate root có quan hệ many-to-many qua join entity, ưu tiên khởi tạo collection navigation ngay trên root entity.

### Đúng

CreateMap<<CreateEntityRequest>, <Entity>>()
    .ForMember(
        x => x.<JoinEntity>Items,
        opt => opt.MapFrom(src =>
            src.<RelatedEntity>Ids!
                .Select(id => new <JoinEntity>
                {
                    <RelatedEntity>Id = id
                })
                .ToList()
        )
    );

Service chỉ add root entity một lần:

<Entity> entity = mapper.Map<<Entity>>(request);

await <RepositoryAbstraction>
    .Repository<<Entity>>()
    .AddAsync(entity, cancellationToken);

EF Core sẽ resolve FK khi save nếu navigation property đã được wire đúng.

### Tránh

await <RepositoryAbstraction>
    .Repository<<Entity>>()
    .AddAsync(entity, cancellationToken);

ICollection<<JoinEntity>> joinEntities = request.<RelatedEntity>Ids!
    .Select(id => new <JoinEntity>
    {
        <Entity>Id = entity.Id,
        <RelatedEntity>Id = id
    })
    .ToList();

await <RepositoryAbstraction>
    .Repository<<JoinEntity>>()
    .AddRangeAsync(joinEntities, cancellationToken);

Tránh add root trước rồi tự tạo join entity riêng nếu không cần thiết. Cách này dễ làm service phức tạp, dễ sai FK, và có thể cần transaction không cần thiết.

---

## DeleteBehavior Rules

Luôn khai báo `OnDelete(...)` rõ ràng. Không dựa vào default của provider.

| DeleteBehavior | Khi dùng                                                                                        |
| -------------- | ----------------------------------------------------------------------------------------------- |
| `Restrict`     | Dùng mặc định cho hầu hết FK để tránh mất dữ liệu ngoài ý muốn                                  |
| `Cascade`      | Dùng khi child thực sự thuộc lifecycle của parent, ví dụ join record, token, owned child record |
| `SetNull`      | Dùng khi child có thể tồn tại độc lập sau khi parent bị xóa và FK nullable                      |
| `NoAction`     | Dùng khi DB constraint hoặc provider-specific behavior yêu cầu                                  |

---

## Concurrency Token

Không phải entity nào cũng cần optimistic concurrency, nhưng với bản ghi có nguy cơ bị nhiều actor cùng sửa, nên cân nhắc concurrency token.

Các hướng thường gặp:

- `rowversion` / timestamp của provider
- field version số nguyên
- field updated-at dùng như compare token nếu project chấp nhận tradeoff đó

Ví dụ generic:

```csharp
builder.Property(x => x.RowVersion)
    .IsRowVersion();
```

Rules:

- Chỉ thêm concurrency token cho entity có nhu cầu bảo vệ update đồng thời.
- Nếu project map concurrency ra HTTP/API contract, service/API cũng phải xử lý conflict rõ ràng.
- Không giả định mọi provider hỗ trợ cùng một cơ chế; bind theo provider/convention của project.

---

## JSON Column

Nếu project dùng JSON column, khai báo theo provider convention.

Generic:

[Column(TypeName = "<JsonColumnType>")]
public <JsonPayloadType>? <JsonPayloadProperty> { get; set; }

Ví dụ PostgreSQL:

[Column(TypeName = "jsonb")]
public <JsonPayloadType>? <JsonPayloadProperty> { get; set; }

Nếu project không dùng JSON column type riêng, có thể dùng converter hoặc string column tùy convention.

---

## Enum Status

Không dùng `bool` cho status nghiệp vụ có khả năng mở rộng.

public enum <Entity>Status
{
    Active = 1,
    Inactive = 2,
    Pending = 3
}

Entity:

public <Entity>Status Status { get; set; } = <Entity>Status.Active;

Configuration:

builder.Property(x => x.Status)
    .HasDefaultValue(<Entity>Status.Active);

---

## Migration Rules

* Không tự thay đổi schema nếu user chưa yêu cầu rõ.
* Không tự chạy migration.
* Không tự tạo migration file, kể cả khi user đã đồng ý thay đổi entity/schema. Migration file do user tự chạy lệnh bằng tay để sinh ra.
* Agent chỉ được sửa entity/configuration/schema code theo task, sau đó ghi rõ trong report/test guide:
  * schema đã thay đổi phần nào
  * repo/project migrator nào cần chạy
  * user cần tự chạy lệnh migration để sinh file
  * build/test runtime có thể cần migration trước khi verify DB
* Nếu cần thêm/sửa/xóa table, column, index, relationship, enum hoặc constraint, phải nêu rõ thay đổi DB schema.
* Không trộn schema refactor với business logic change nếu không cần thiết.

### Khi đổi schema, phải nhìn thêm các tác động sau nếu có liên quan

- index hiện có còn phù hợp không
- concurrency token có cần thêm/cập nhật không
- delete behavior có bị thay đổi ngầm không
- dữ liệu cũ có cần backfill hoặc script migrate không
- unique constraint mới có thể fail trên dữ liệu hiện tại không

---

## Stable Pagination Với Tie-Breaker

Khi phân trang trong cơ sở dữ liệu quan hệ (PostgreSQL, SQL Server), sắp xếp theo một trường không duy nhất (như `CreatedAt`) không đảm bảo thứ tự cố định.
Các bản ghi có cùng timestamp có thể bị tráo đổi vị trí giữa các lần truy vấn.
Hậu quả là người dùng thấy bản ghi bị lặp lại hoặc bị biến mất khi lật từ Trang 1 sang Trang 2.

### Quy tắc bắt buộc:
Luôn thêm khóa chính (`Id`) làm tie-breaker cuối cùng trong mọi câu lệnh phân trang:

```csharp
IQueryable<TResponse> query = repository.Find(predicate, isAsNoTracking: true)
    .ProjectTo<TResponse>(mapper.ConfigurationProvider);

query = string.IsNullOrWhiteSpace(request.SortQuery)
    ? query.OrderByDescending(x => x.CreatedAt).ThenByDescending(x => x.Id)
    : query.ApplySort($"{nameof(TResponse.CreatedAt)} desc", request.SortQuery);

return await query.ToPagedListAsync(request.Current, request.PageSize, ct);
```

---

## Tối Ưu Subquery Và Ranh Giới `Contains`

Tránh viết các điều kiện lồng nhau sinh ra Correlated Subquery chậm chạp trong SQL.

### Quy tắc chọn phương án:
1. **Khi tập ID nhỏ (< 1.000 phần tử):** Có thể truy vấn danh sách ID từ bảng con vào bộ nhớ rồi dùng `.Where(x => ids.Contains(x.Id))`.
2. **Khi tập ID lớn hoặc không xác định trước số lượng:** Bắt buộc giữ danh sách ID ở dạng `IQueryable` để Database Engine tự tối ưu thành `EXISTS` hoặc `INNER JOIN`:
   ```csharp
   // Giữ dạng IQueryable, không gọi ToListAsync() sớm
   IQueryable<Guid> matchedCustomerIds = wristbandRepo.Find(w => w.RfidUid.Contains(rfid))
       .Select(w => w.CustomerId);

   var customers = await customerRepo.Find(c => matchedCustomerIds.Contains(c.Id))
       .ToListAsync(ct);
   ```

---

## Cascading Soft Delete Cho Domain Aggregates

Cơ chế `ON DELETE CASCADE` của cơ sở dữ liệu chỉ hoạt động với lệnh `DELETE` vật lý.
Khi thực hiện Soft Delete (`DeletedAt != null`), database hoàn toàn không tự động xóa mềm các bảng con.

### Quy tắc xử lý:
- Service nghiệp vụ của Root Aggregate chịu trách nhiệm cập nhật `DeletedAt` cho toàn bộ cây quan hệ phụ thuộc.
- Bảo vệ các tài nguyên dùng chung (tài khoản tích hợp, cấu hình chung) không bị xóa mềm theo entity cha.
- Sử dụng Global Query Filter `builder.HasQueryFilter(x => x.DeletedAt == null)` để tự động ẩn dữ liệu đã xóa mềm khỏi các câu truy vấn.

---

## Index Cho Truy Vấn Trong Critical Section

Mọi truy vấn thực thi bên trong Distributed Lock hoặc Database Transaction phải có Index bao phủ (Covering Index).
Table Scan bên trong Critical Section làm tăng thời gian giữ khóa, gây nghẽn toàn bộ luồng xử lý của hệ thống.

---

## Phòng Chống "JOIN Hell" & Tối Ưu B-Tree Trong EF Core

Khi thiết kế Entity và quan hệ trong EF Core cho các hệ thống chịu tải cao:

### 1. Tránh Clustered Index Phân Mảnh (UUIDv7 vs Random Guid)
- **Cạm bẫy**: Dùng `Guid.NewGuid()` sinh UUID v4 ngẫu nhiên làm Clustered Primary Key. Mỗi bản ghi chèn mới nhảy vào vị trí ngẫu nhiên giữa trang B-Tree, gây hiện tượng **Page Splits liên tục**, làm phình to dung lượng ổ đĩa gấp 3-4 lần và nghẽn IOPS ghi.
- **Quy chuẩn**: Sử dụng **UUIDv7 (Time-ordered)** hoặc `BIGINT IDENTITY` để bản ghi luôn được chèn tuần tự vào cuối trang B-Tree.

### 2. Triệt Tiêu Cartesian Product Khi Truy Vấn Quan Hệ
- **Cạm bẫy**: Nối 3-4 `Include(...)` cho các collection con trong một câu lệnh query, khiến database nhân chéo số dòng trả về hàng chục lần.
- **Quy chuẩn**: 
  - Chỉ dùng `ProjectTo<TResponse>` để database tự tối ưu câu lệnh `SELECT`.
  - Nếu bắt buộc load tracking nhiều collection con, dùng `.AsSplitQuery()` để tách thành các câu lệnh riêng biệt an toàn.

### 3. Quy Tắc Lưu Trữ Audit Snapshot
- Với các thực thể giao dịch (Đơn hàng, Hóa đơn, Giao dịch đổi điểm):
  - Khai báo các trường snapshot (`PriceSnapshot`, `RewardTitleSnapshot`, `PointsSpent`) trực tiếp trên Entity.
  - Tuyệt đối không query động ngược lại bảng Catalog hiện tại để lấy giá khi xuất lịch sử giao dịch.

### 4. Xử Lý Đột Biến Tập Lớn (Bulk Mutation: Set-Based Over Tracking)

#### Cạm bẫy Change Tracker N+1:
Dùng `RemoveRange` hoặc `UpdateRange` nạp hàng nghìn dòng vào Change Tracker khiến EF Core phát sinh hàng nghìn câu SQL đơn lẻ, làm nghẽn mạng và timeout (ví dụ: xóa 14.000 dòng mất hơn 100 giây thay vì 200 mili-giây).

```csharp
// ❌ SAI: Change Tracker nạp toàn bộ vào RAM, sinh N câu lệnh DELETE đơn lẻ
var staleItems = await dbContext.Schedules
    .Where(x => x.CampaignId == campaignId && x.AirDate < cutoffDate)
    .ToListAsync(ct);
dbContext.Schedules.RemoveRange(staleItems); // Gây nghẽn Change Tracker
await dbContext.SaveChangesAsync(ct);       // Bão SQL DELETE từng dòng
```

#### Quy chuẩn xử lý chuẩn mực:
- **ExecuteDeleteAsync / ExecuteUpdateAsync (EF Core 7+)**: Database Engine tự thực thi tập hợp (Set-Based) trong đúng 1 lệnh SQL duy nhất, không nạp đối tượng vào RAM:

```csharp
// ✅ ĐÚNG: Set-Based DELETE trong đúng 1 lệnh SQL, thực thi tức thì
await dbContext.Schedules
    .Where(x => x.CampaignId == campaignId && x.AirDate < cutoffDate)
    .ExecuteDeleteAsync(ct);

// ✅ ĐÚNG: Set-Based UPDATE hàng loạt không thông qua Change Tracker
await dbContext.Schedules
    .Where(x => x.CampaignId == campaignId && x.Status == ScheduleStatus.Draft)
    .ExecuteUpdateAsync(setter => setter
        .SetProperty(x => x.Status, ScheduleStatus.Canceled)
        .SetProperty(x => x.UpdatedAt, DateTime.UtcNow), ct);
```

#### Phân tách theo lô tuần tự (Sequential Chunking / Batching):
Khi cần truy vấn hoặc cập nhật tập tham số lớn (vượt ngưỡng hàng nghìn ID), cấm nhét toàn bộ vào một mệnh đề `Contains` duy nhất vì sẽ làm tràn parameter buffer hoặc gây command timeout. Chia thành các lô nhỏ tuần tự (ví dụ: `128` phần tử mỗi lô):

```csharp
// ✅ ĐÚNG: Chunking tuần tự để bảo vệ kết nối Database
foreach (var batchIds in targetIds.Chunk(128))
{
    await dbContext.Schedules
        .Where(x => batchIds.Contains(x.Id))
        .ExecuteUpdateAsync(s => s.SetProperty(x => x.IsActive, false), ct);
}
```

---

## Things to Avoid

| Rule | Why |
| --- | --- |
| Dùng `Guid.NewGuid()` làm Clustered PK | Phá vỡ B-Tree, gây page split và nghẽn IOPS ghi |
| Lồng quá 3 `Include` collection con | Gây Cartesian product bùng nổ dữ liệu và tràn RAM |
| Hard-code entity cụ thể như `Device`, `Voucher` trong guideline chung | Làm guideline khó tái sử dụng |
| Cấu hình entity trực tiếp trong `OnModelCreating` | Làm DbContext phình to và khó maintain |
| Phân trang thiếu tie-breaker `.ThenBy(x => x.Id)` | Dữ liệu bị lặp hoặc mất bản ghi giữa các trang |
| Dùng `Contains` với mảng RAM quá lớn (> 1.000 phần tử) | Vượt giới hạn parameter SQL hoặc tràn bộ nhớ DB |
| Dùng `bool` cho status nghiệp vụ | Không mở rộng được khi có thêm trạng thái |
| Tự chạy migration hoặc tự tạo migration file | Migration file do user tự chạy lệnh bằng tay để sinh ra |
| Bỏ qua soft delete tầng application | Gây mồ côi hoặc lộ dữ liệu rác ở các bảng con |
| Quên lưu snapshot giá/điểm tại thời điểm giao dịch | Sửa giá Catalog làm sai lệch lịch sử giao dịch cũ |

## Done when:
- Cấu hình EF Core có đầy đủ EntityTypeConfiguration, quan hệ, index và quy ước soft delete chuẩn.
- Các truy vấn phân trang đều có tie-breaker Id, tránh Cartesian explosion và bảo vệ cấu trúc B-Tree.

## Next step:
- Kiểm tra kế hoạch thực thi (Execution Plan) của câu truy vấn hoặc tiến hành viết unit/integration test.
