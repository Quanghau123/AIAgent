name: ef-core
description: Pattern EF Core 6+ — cấu hình DbContext, định nghĩa entity, IEntityTypeConfiguration, cấu hình quan hệ, quy tắc migration/schema, provider-specific convention. Load khi làm việc với entity, DbContext, hoặc schema DB. Với repository/query usage, xem `skills/repository/SKILL.md`.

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

## Things to Avoid

| Rule                                                                                                            | Why                                                         |
| --------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------- |
| Hard-code entity cụ thể như `Device`, `Voucher`, `PaymentTransaction`, `OilChangeSession` trong guideline chung | Làm guideline khó tái sử dụng                               |
| Hard-code provider-specific type như `citext`, `jsonb` nếu guideline dùng cho nhiều DB provider                 | Mỗi provider có cách xử lý khác nhau                        |
| Cấu hình entity trực tiếp trong `OnModelCreating`                                                               | Làm DbContext phình to và khó maintain                      |
| Tạo FK một chiều nếu project yêu cầu navigation hai phía                                                        | Dễ làm relationship thiếu rõ ràng                           |
| Omit `OnDelete`                                                                                                 | Provider default có thể khác nhau                           |
| Dùng `bool` cho status nghiệp vụ                                                                                | Không mở rộng được khi có thêm trạng thái                   |
| Tự chạy migration hoặc tự tạo migration file                                                                    | Migration file do user tự chạy lệnh bằng tay để sinh ra |
| Add root entity rồi add join entity riêng khi có thể wire navigation collection                                 | Dễ phức tạp hóa service và sai FK                           |
| Thêm index hàng loạt mà không dựa trên query/access pattern                                                     | Tăng chi phí write và có thể không giúp query thật          |
| Coi concurrency token là bắt buộc cho mọi entity                                                                | Tăng complexity không cần thiết cho flow đơn giản           |
