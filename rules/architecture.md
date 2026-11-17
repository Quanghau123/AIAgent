---
trigger: model_decision
description: Layer structure, dependency rules, module organization, cross-module communication, exception/response pattern, async rules, and core architecture conventions for <ProjectName>
---

# <ProjectName> Architecture Rules

## Project Binding Section

> Section này bind convention riêng của từng project.
> Khi áp dụng sang project khác, chỉ thay phần binding này, không sửa core architecture principles.

| Placeholder                 | Project-specific value                                                 |
| --------------------------- | ---------------------------------------------------------------------- |
| `<ProjectName>`             | Tên project                                                            |
| `<LayerOrder>`              | Thứ tự layer, ví dụ: `Core → Infrastructure → Web`                     |
| `<CoreLayer>`               | Domain/core layer, ví dụ: `src/Core/`                                  |
| `<InfrastructureLayer>`     | Infrastructure/business layer, ví dụ: `src/Infrastructure/`            |
| `<WebLayer>`                | API/presentation layer, ví dụ: `src/Web/`                              |
| `<ApplicationLayer>`        | Application layer nếu có                                               |
| `<ModuleRoot>`              | Folder module, ví dụ: `src/Infrastructure/Modules/[Name]/`             |
| `<FacadeRoot>`              | Folder subsystem/facade nếu có                                         |
| `<StartupRegistrationFile>` | File đăng ký DI/startup, ví dụ: `Startup.cs`, `Program.cs`             |
| `<BaseEntity>`              | Base entity class                                                      |
| `<CustomExceptionBase>`     | Base exception class                                                   |
| `<ExceptionMiddleware>`     | Middleware xử lý exception                                             |
| `<ErrorResponseWrapper>`    | Error response wrapper                                                 |
| `<SuccessResponseWrapper>`  | Success response wrapper                                               |
| `<PermissionAttribute>`     | Authorization attribute nếu có                                         |
| `<ServiceMarkerInterfaces>` | Marker interfaces cho DI nếu có                                        |
| `<UnitOfWorkAbstraction>`   | Repository/unit of work abstraction                                    |
| `<MappingLibrary>`          | Mapping library, ví dụ: AutoMapper, Mapster, manual mapping            |
| `<ProjectionMethod>`        | Query projection method, ví dụ: `ProjectTo`, `Select`, `ProjectToType` |
| `<MediatorLibrary>`         | Mediator/message bus library, ví dụ: MediatR                           |
| `<DomainEventInterface>`    | Interface/base type cho domain event                                   |
| `<LoggingLibrary>`          | Logging library, ví dụ: Serilog                                        |
| `<AllowedCoreDependencies>` | External dependencies được phép trong Core                             |
| `<ApiControllerBase>`       | Base controller nếu có                                                 |
| `<BuildCommand>`            | Build command, ví dụ: `dotnet build`                                   |

---

# Architecture Rules

## Layer Structure

Project phải tuân thủ `<LayerOrder>`.

Ví dụ service-based project:

<CoreLayer> → <InfrastructureLayer> → <WebLayer>

Ví dụ Clean Architecture / CQRS project:

<CoreLayer> → <ApplicationLayer> → <InfrastructureLayer> → <WebLayer>

---

## Layer Responsibilities

### `<CoreLayer>`

Chỉ chứa domain primitives và abstraction nền tảng.

Allowed examples:

<BaseEntity>
<CustomExceptionBase>
<ServiceMarkerInterfaces>
Domain enums
Domain constants
Shared abstractions

Rules:

- Không phụ thuộc vào Infrastructure.
- Không phụ thuộc vào Web/API layer.
- Không chứa business workflow phụ thuộc database, HTTP, infra-cache, queue, email, file storage.
- External dependency trong Core chỉ được phép nếu nằm trong `<AllowedCoreDependencies>`.

---

### `<InfrastructureLayer>`

Chứa business logic, persistence, external integration, code-repository implementation, module implementation.

Allowed examples:

<ModuleRoot>/
<FacadeRoot>/
Persistence/
External integrations/
Background jobs/
Repository implementation/
Mapping configuration/

Rules:

- Infrastructure có thể phụ thuộc Core.
- Infrastructure không phụ thuộc Web/API.
- Business logic chính nằm ở service/use-case/handler trong layer này nếu project không có Application layer.
- Tất cả registration vào DI đi qua `<StartupRegistrationFile>` hoặc convention startup tương ứng.

---

### `<ApplicationLayer>`

Chỉ áp dụng nếu project có Application layer.

Allowed examples:

Commands/
Queries/
Handlers/
DTO contracts/
Validators/
Interfaces/

Rules:

- Application phụ thuộc Core.
- Application không phụ thuộc Web.
- Infrastructure implement abstraction do Application/Core định nghĩa.
- Controller gọi Application service/mediator/use-case, không gọi repository trực tiếp.

---

### `<WebLayer>`

Chỉ là entry point HTTP/API.

Allowed examples:

Controllers/
Route groups/
Middlewares/
Filters/
Program.cs
Authentication/authorization setup

Rules:

- Controller delegate 100% sang service/use-case/mediator.
- Không chứa business logic.
- Không truy cập database trực tiếp.
- Không inject repository/unit-of-work trực tiếp nếu project convention cấm.
- Không xử lý domain validation phức tạp trong controller.

---

## Dependency Rules

| Allowed                                                          | Forbidden                                                                   |
| ---------------------------------------------------------------- | --------------------------------------------------------------------------- |
| `<InfrastructureLayer>` → `<CoreLayer>`                          | `<CoreLayer>` → `<InfrastructureLayer>`                                     |
| `<WebLayer>` → `<InfrastructureLayer>` hoặc `<ApplicationLayer>` | `<CoreLayer>` → `<WebLayer>`                                                |
| Module → shared facade cùng layer nếu convention cho phép        | `<WebLayer>` → `<CoreLayer>` trực tiếp nếu project cấm                      |
| Cross-module reference khi ownership rõ ràng                     | Cross-module service injection nếu project yêu cầu mediator/message pattern |

Core phải giữ dependency tối thiểu. Không thêm package vào Core nếu package đó liên quan database, HTTP, queue, infra-cache, file storage, infra-logging infrastructure, hoặc external service.

---

## Module Organization

Module nằm tại `<ModuleRoot>`.

Generic structure:

<Resource>/
├── <EntityFolder>/ # Entities + persistence configuration
├── <RequestFolder>/ # Input DTOs + validators
├── <ResponseFolder>/ # Output DTOs
├── <ServiceFolder>/ # Business logic / use cases
├── <MappingFolder>/ # Mapping/projection config
├── <ValidationFolder>/ # Domain validation/query helpers
├── <CommandFolder>/ # Cross-module commands if applicable
├── <QueryFolder>/ # Cross-module queries if applicable
├── <EventFolder>/ # Domain events if applicable
└── ...

Rules:

- Mỗi top-level API resource nên có module/service boundary riêng.
- Child entity, join entity, hoặc value object không có lifecycle/API riêng nằm trong module cha.
- Module có thể chia sẻ cùng `<DbContext>` và `<UnitOfWorkAbstraction>` nếu project dùng shared persistence.
- Không ép module thành independent microservice nếu project đang là modular monolith.

---

## Service & DI Pattern

Service/use-case class phải đi qua DI convention của project.

Generic rules:

- Depend on abstraction, not concrete implementation.
- Service interface public nếu layer khác cần consume.
- Implementation có thể internal nếu không cần expose.
- Dùng `<ServiceMarkerInterfaces>` nếu project auto-register bằng marker interface/scanning.
- Constructor injection only.
- Không `new` infrastructure service trong business logic.
- Large service có thể split bằng partial class hoặc tách use-case class theo convention.

Example:

public interface I<Resource>Service : <ScopedServiceMarker>
{
Task<<Resource>Response> GetAsync(
Guid id,
CancellationToken cancellationToken = default);
}

internal class <Resource>Service : I<Resource>Service
{
private readonly <UnitOfWorkAbstraction> unitOfWork;

    public <Resource>Service(<UnitOfWorkAbstraction> unitOfWork)
    {
        this.unitOfWork = unitOfWork;
    }

}

---

## Repository / Persistence Pattern

Database access phải đi qua persistence abstraction của project.

Rules:

- Không inject `<DbContext>` trực tiếp vào service/use-case nếu project dùng `<UnitOfWorkAbstraction>`.
- Không inject repository vào controller.
- Read-only API response query nên projection trực tiếp trên `IQueryable`.
- Dùng no-tracking cho query chỉ đọc.
- Dùng `AnyAsync(...)` cho existence check.
- Không `.ToListAsync()` rồi mới filter/sort/search trong memory.
- Transaction chỉ dùng khi nhiều write operation cần atomic.

Generic example:

<Resource>Response response = await unitOfWork.Repository<<Resource>>()
.Find(x => x.Id == id, isAsNoTracking: true)
.<ProjectionMethod><<Resource>Response>(<MappingConfiguration>)
.FirstOrDefaultAsync(cancellationToken)
?? throw new <NotFoundException>(<MessageProvider>.NotFound());

---

## Controller / API Pattern

Controller hoặc endpoint chỉ làm HTTP orchestration.

Rules:

- Inherit `<ApiControllerBase>` nếu project có.
- Inject service/use-case của module hiện tại.
- Không chứa business logic.
- Không gọi repository/unit-of-work trực tiếp.
- Return success wrapper theo `<SuccessResponseWrapper>` convention.
- Authorization dùng `<PermissionAttribute>` hoặc policy convention của project.
- Không trả error manually nếu project có global exception middleware.

Generic example:

[ApiController]
[Route("api/<resources>")]
public class <Resource>Controller : <ApiControllerBase>
{
private readonly I<Resource>Service resourceService;

    public <Resource>Controller(I<Resource>Service resourceService)
    {
        this.resourceService = resourceService;
    }

    [HttpGet("{id:guid}")]
    public async Task<IActionResult> GetAsync(
        Guid id,
        CancellationToken cancellationToken = default)
    {
        <Resource>Response response = await resourceService.GetAsync(id, cancellationToken);
        return <SuccessResponseWrapper>(response);
    }

}

---

## Exception & Response Pattern

Dùng typed exception và global exception middleware.

// Correct
throw new <BadRequestException>("Resource not found");
throw new <ForbiddenException>("No access");

Không trả lỗi thủ công trong controller/service:

// Forbidden
return BadRequest(new { message = "..." });

Không dùng `Result<T>` pattern nếu project convention là exception-driven:

// Forbidden if project uses exception middleware
return Result.Failure("...");

Rules:

- Tất cả business/application exception inherit `<CustomExceptionBase>`.
- `<ExceptionMiddleware>` convert exception sang `<ErrorResponseWrapper>`.
- Controller chỉ return success response.
- Error response shape được quản lý tập trung.

---

## Cross-Module Communication Pattern

Nếu module A cần tương tác module B, dùng pattern được bind trong `<MediatorLibrary>` / `<DomainEventPattern>`.

### General Rules

- Controller chỉ inject main service/use-case của module hiện tại.
- Service module A không inject trực tiếp service interface của module B nếu project yêu cầu mediator/message pattern.
- Cross-module read dùng query/request.
- Cross-module write dùng command/request.
- Fire-and-forget side effect dùng event/notification.
- Query/command/handler nên nằm ở module owner của dữ liệu hoặc operation.

---

## Cross-Module Read Query

Khi module A cần đọc dữ liệu owned bởi module B:

// Module B — owns data
public record Search<ResourceB>For<ResourceA>Query(
Guid resourceAId,
<QueryRequestBase> Query)
: IRequest<<PaginationResponse><<ResourceB>Response>>;

public class Search<ResourceB>For<ResourceA>Handler
: IRequestHandler<
Search<ResourceB>For<ResourceA>Query,
<PaginationResponse><<ResourceB>Response>>
{
public async Task<<PaginationResponse><<ResourceB>Response>> Handle(
Search<ResourceB>For<ResourceA>Query request,
CancellationToken cancellationToken)
{
// Query data owned by Module B
}
}

Module A chỉ gửi query:

return await mediator.Send(
new Search<ResourceB>For<ResourceA>Query(resourceAId, query),
cancellationToken);

Không inject `I<ResourceB>Service` trực tiếp vào `ResourceAService` nếu project cấm cross-module service injection.

---

## Cross-Module Write Command

Khi module A cần kích hoạt write operation owned bởi module B:

// Module B — owns operation
public record Execute<ResourceB>OperationCommand(
Guid resourceAId,
Guid resourceBId)
: IRequest<<ResourceB>OperationResult>;

public class Execute<ResourceB>OperationHandler
: IRequestHandler<Execute<ResourceB>OperationCommand, <ResourceB>OperationResult>
{
public async Task<<ResourceB>OperationResult> Handle(
Execute<ResourceB>OperationCommand request,
CancellationToken cancellationToken)
{
// Perform write operation owned by Module B
}
}

Module A:

<ResourceB>OperationResult result = await mediator.Send(
new Execute<ResourceB>OperationCommand(resourceAId, resourceBId),
cancellationToken);

---

## Domain Event Pattern

Dùng domain event khi có side effect cross-module hoặc fire-and-forget behavior.

Generic event:

public record <Resource>ChangedEvent(
Guid ResourceId,
string? Reason)
: <DomainEventInterface>;

Generic handler:

public class <Resource>ChangedHandler
: INotificationHandler<<Resource>ChangedEvent>
{
private readonly <UnitOfWorkAbstraction> unitOfWork;

    public <Resource>ChangedHandler(<UnitOfWorkAbstraction> unitOfWork)
    {
        this.unitOfWork = unitOfWork;
    }

    public async Task Handle(
        <Resource>ChangedEvent notification,
        CancellationToken cancellationToken)
    {
        // Side effect: persist notification, send message, sync module, etc.
    }

}

Publish event từ service/use-case sau primary write:

await unitOfWork.Repository<<Resource>>()
.AddAsync(resource, cancellationToken);

await mediator.Publish(
new <Resource>ChangedEvent(resource.Id, reason),
cancellationToken);

Rules:

- Inject mediator vào service/use-case, không inject vào controller trừ project convention cho phép.
- `Send` dành cho command/query có response.
- `Publish` dành cho event side effect.
- Không dùng event cho logic nội bộ đơn giản trong cùng service nếu direct method/private method rõ hơn.
- Event nên là `record` nếu project dùng immutable event convention.

---

## Mediator File Organization

Nếu project dùng mediator pattern:

- Mỗi interaction unit nằm trong một file.
- Request/command/query/event và handler tương ứng có thể đặt cùng file nếu convention yêu cầu.
- Không split request và handler nếu project convention yêu cầu same-file.
- Mỗi file chỉ nên chứa một interaction type chính.

Generic:

// Correct if project uses same-file convention
public record <Action><Resource>Command(...) : IRequest<<Action>Result>;

public class <Action><Resource>Handler
: IRequestHandler<<Action><Resource>Command, <Action>Result>
{
// ...
}

---

## Entity Pattern

Rules:

- Entity inherit `<BaseEntity>` nếu project có base entity convention.
- Entity configuration nằm trong `IEntityTypeConfiguration<T>` hoặc persistence configuration riêng.
- Không cấu hình entity trực tiếp trong DbContext nếu project dùng configuration class convention.
- Không dùng Data Annotation trực tiếp trên entity nếu project yêu cầu Fluent API only.
- Relationship phải có delete behavior rõ ràng.
- Không thay đổi schema/migration khi chưa có user confirmation.

---

## Mapping Pattern

Rules:

- Mapping/projection theo `<MappingLibrary>`.
- Không hard-code AutoMapper nếu project có thể dùng Mapster/manual mapping.
- Read-only query nên projection trực tiếp từ query provider.
- Mapping update nên map vào existing entity, không tạo entity mới nếu entity đang tracked.
- Mapping config đặt theo module/resource convention.

Generic:

CreateMap<<Resource>, <Resource>Response>();
CreateMap<<CreateResourceRequest>, <Resource>>();
CreateMap<<UpdateResourceRequest>, <Resource>>();

Nếu project không dùng profile-based mapping, thay bằng convention tương ứng.

---

## Async Pattern

Rules:

- Tất cả I/O operations phải async/await.
- Async method có I/O phải khai báo:

CancellationToken cancellationToken = default

- Forward `cancellationToken` đến mọi downstream async call: repository, mediator, external service, file storage, infra-cache, queue.
- Không dùng `.Result` hoặc `.Wait()`.

Correct:

await unitOfWork.Repository<<Resource>>()
.AddAsync(resource, cancellationToken);

await mediator.Publish(
new <Resource>ChangedEvent(resource.Id),
cancellationToken);

Forbidden:

unitOfWork.Repository<<Resource>>()
.AddAsync(resource)
.Result;

---

## OOP & SOLID Principles

### Single Responsibility

Mỗi class/method làm một việc rõ ràng. Không có ngoại lệ cho code sản xuất.

Rules:

- Service method orchestrates one use case.
- Extract private method hoặc service riêng cho sub-step nếu method quá dài.
- Không trộn persistence, business rule, HTTP concern, infra-logging, mapping, validation trong cùng method.
- Validation đặt ở validator riêng (theo Validations/ convention), không viết inline trong service method.
- Logging qua structured logger interface, không dùng Console.WriteLine.
- Mapping (Entity → Response, Request → Entity) đặt ở Mapping profile/class riêng (theo Mappings/ convention), không manual map trong service.
- API/controller chỉ làm routing + gọi service, không chứa business logic, không query DB, không map dữ liệu.
- Background job handler chỉ orchestrates job flow; business logic gọi qua service.
- Module structure khuyến nghị:

  Modules/<ModuleName>/
    Entities/
    Requests/
    Responses/
    Services/
    Validations/
    Mappings/
    Settings/
    BackgroundJobs/
    Seeders/

- Chỉ thêm thư mục con khi thực sự cần; module nhỏ có thể gộp vào Services/.
- Hàm 3-5 dòng không bắt buộc tách thư mục; private method trong cùng class đủ.

### Open/Closed

Extend behavior bằng implementation/handler mới thay vì sửa switch/if lớn.

Examples:

- Thêm handler mới cho event mới.
- Thêm service implementation mới cho integration mới.
- Dùng DI scanning thay vì switch theo type nếu phù hợp.

### Liskov Substitution

Derived type phải thay thế được base type mà không đổi semantic.

Avoid:

- Override method rồi throw unexpected exception.
- Derived class phá contract của base/interface.

### Interface Segregation

Interface nên nhỏ và role-specific.

Rules:

- Không ép caller phụ thuộc method không dùng.
- Split interface lớn nếu có nhiều nhóm caller khác nhau.
- Với service quá lớn, cân nhắc partial hoặc use-case service riêng theo convention project.

### Dependency Inversion

Depend on abstraction, not concrete implementation.

Rules:

- Inject `I<Resource>Service`, `<UnitOfWorkAbstraction>`, interface gateway.
- Không `new` infrastructure service trong business logic.
- Không gọi concrete external client trực tiếp nếu đã có abstraction.

---

## General Best Practices

### Guard Clauses First

Validate input và required lookup ở đầu method.

<Resource> resource = await unitOfWork.Repository<<Resource>>()
.Find(x => x.Id == id)
.FirstOrDefaultAsync(cancellationToken)
?? throw new <BadRequestException>(<MessageProvider>.NotFound());

### Immutability

- Prefer `readonly` fields.
- Dùng `record` cho event/value object nếu phù hợp.
- Tránh mutable shared state trong singleton service.

### Naming

- Tên phải thể hiện intent.
- Tránh suffix mơ hồ như `Manager`, `Helper`, `Utils` nếu không có nghĩa rõ.
- Dùng `<Resource>Service`, `<Action><Resource>Command`, `<Resource>Response` theo convention.

### No Magic Strings / Numbers

Dùng:

const
enum
static class members
resource/action constants
message provider
configuration options

Không hard-code literal lặp lại trong business logic.

### Null Handling

Dùng `?? throw` cho required lookup.

<Resource> resource = await query.FirstOrDefaultAsync(cancellationToken)
?? throw new <BadRequestException>(<MessageProvider>.NotFound());

Tránh scattered null checks không có ý nghĩa business rõ ràng.

### `var` Usage

- Dùng `var` khi right-hand side rõ type.
- Dùng explicit type khi clarity quan trọng hoặc expression dài/phức tạp.

### Avoid Premature Abstraction

Không tạo base class/generic abstraction nếu chưa có ít nhất 2 concrete use cases.

### No Side Effects in Properties

Properties phải là pure reads. Mutation đặt trong method.

### Logging

Dùng structured logging qua `<LoggingLibrary>`.

logger.LogInformation(
"Processed resource {ResourceId}",
resourceId);

Không dùng:

Console.WriteLine("...");

Trừ khi project/tooling cho phép trong script/debug tạm thời.

---

## Performance Rules

### Push Query Work to Database

Không materialize full set rồi filter/sort/search trong memory.

Forbidden:

List<<Resource>> resources = await unitOfWork.Repository<<Resource>>()
.Find(x => x.IsActive)
.ToListAsync(cancellationToken);

resources = resources
.OrderBy(x => x.CreatedAt)
.Where(x => x.Status == <ResourceStatus>.Active)
.ToList();

Correct:

List<<Resource>> resources = await unitOfWork.Repository<<Resource>>()
.Find(x => x.IsActive)
.Where(x => x.Status == <ResourceStatus>.Active)
.OrderBy(x => x.CreatedAt)
.ToListAsync(cancellationToken);

### Stream When Processing Can Stop Early

Nếu cần xử lý từng row và có thể dừng sớm, dùng async stream nếu ORM/provider hỗ trợ.

IAsyncEnumerable<<Resource>> stream = unitOfWork.Repository<<Resource>>()
.Find(x => x.OwnerId == ownerId)
.Where(x => x.RemainingAmount > 0)
.OrderBy(x => x.ExpiresAt == null ? DateTimeOffset.MaxValue : x.ExpiresAt)
.AsAsyncEnumerable();

await foreach (<Resource> item in stream.WithCancellation(cancellationToken))
{
if (done)
{
break;
}

    // Process item

}

### Avoid N+1 Read Queries

N+1 read thường xuất hiện khi lấy một danh sách rồi lại query relation/reference cho từng item trong loop.

Không:

```csharp
List<<Resource>> resources = await unitOfWork.Repository<<Resource>>()
    .Find(x => x.IsActive, isAsNoTracking: true)
    .ToListAsync(cancellationToken);

foreach (<Resource> resource in resources)
{
    resource.<Children> = await unitOfWork.Repository<<ChildResource>>()
        .Find(x => x.<Resource>Id == resource.Id, isAsNoTracking: true)
        .ToListAsync(cancellationToken);
}
```

Ưu tiên một trong các hướng tùy tình huống:

- projection trực tiếp sang response nếu chỉ cần read-only output
- `Include(...)` khi business logic thực sự cần navigation đã materialize
- preload batch records rồi group/join trong memory trên tập dữ liệu đã giới hạn
- nhiều query có chủ đích nếu cần tránh cartesian explosion hoặc graph quá lớn

### Avoid N+1 Write Loops

Dùng batch/range/bulk operation nếu có thể.

await unitOfWork.Repository<<Resource>>()
.UpdateRangeAsync(resources, cancellationToken);

Không:

foreach (<Resource> resource in resources)
{
await unitOfWork.Repository<<Resource>>()
.UpdateAsync(resource, cancellationToken);
}

### Query Shape Trade-offs

Không ép mọi flow phải dùng một single query thật lớn.

- Single-query projection thường phù hợp cho list/detail read-only đơn giản.
- Split query hoặc nhiều query batch có thể hợp lý hơn khi có nhiều collection relation hoặc query graph quá nặng.
- Lazy loading, nếu project bật, phải dùng rất cẩn thận vì dễ sinh N+1 read ngoài ý muốn.

### Concurrency Awareness

Không phải resource nào cũng cần optimistic concurrency, nhưng với record có nhiều actor cùng sửa, kiến trúc nên xác định rõ một trong các hướng:

- concurrency token / `rowversion`
- business lock
- append-only hoặc immutable model để tránh update collision

Không để update flow silently overwrite nếu domain có yêu cầu bảo toàn thay đổi đồng thời.

### Observability for Hot Paths

Với endpoint/query nóng:

- nên có structured logging, tracing, metrics, hoặc profiling phù hợp với stack
- không log tràn lan SQL/raw parameter nhạy cảm
- chỉ tối ưu sâu sau khi đo được bottleneck thật

---

## Things to Avoid

| Rule                                                                         | Why                               |
| ---------------------------------------------------------------------------- | --------------------------------- |
| Core phụ thuộc Infrastructure/Web                                            | Đảo chiều dependency              |
| Controller chứa business logic                                               | HTTP layer phải mỏng              |
| Controller inject repository/unit-of-work                                    | DB access thuộc service/use-case  |
| Service module A inject trực tiếp service module B khi project dùng mediator | Tăng coupling cross-module        |
| Hàm service vừa validate, vừa map, vừa log, vừa xử lý nghiệp vụ             | Vi phạm SRP, khó test/maintain    |
| Validation inline trong service method thay vì validator riêng               | Vi phạm SRP, khó reuse            |
| Manual mapping Request→Entity hoặc Entity→Response trong service             | Vi phạm SRP, khó maintain mapping |
| Return error thủ công nếu có exception middleware                            | Làm response không nhất quán      |
| Dùng `.Result` hoặc `.Wait()`                                                | Dễ deadlock và mất async flow     |
| `.ToListAsync()` rồi mới filter/sort/search                                  | Performance anti-pattern          |
| Tạo abstraction quá sớm                                                      | Làm code phức tạp không cần thiết |
| Dùng magic string/number trong business logic                                | Khó maintain và dễ sai            |
| Logging bằng `Console.WriteLine` trong app runtime                           | Không structured, khó trace       |
