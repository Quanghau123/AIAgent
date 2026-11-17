---
trigger: model_decision
description: Quy ước coding cho đặt tên, Request/Parameters, method naming, message keys, XML doc comments, validation, tổ chức folder module, và quy tắc mỗi file một class cho <ProjectName>. Không bao gồm DI, controller, code-repository, mapping, hoặc EF Core nếu các phần đó đã có rule/skill riêng.
---

# Coding Conventions cho <ProjectName>

> Quy tắc này bổ sung cho architecture rules và các skill/rule chuyên biệt.
> Nếu có conflict với skill/rule chuyên biệt thì ưu tiên skill/rule chuyên biệt.

---

## Project Binding Section

> Section này bind convention riêng của từng project.
> Khi áp dụng sang project khác, chỉ thay phần binding này, không sửa core convention.

| Placeholder                   | Project-specific value                                      |
| ----------------------------- | ----------------------------------------------------------- |
| `<ProjectName>`               | Tên project                                                 |
| `<ModuleRoot>`                | Folder module chính                                         |
| `<EntityFolder>`              | Folder entity                                               |
| `<RequestFolder>`             | Folder request DTO                                          |
| `<ParameterFolder>`           | Folder parameter DTO cho logic nội bộ                       |
| `<ResponseFolder>`            | Folder response DTO                                         |
| `<ServiceFolder>`             | Folder service/use-case                                     |
| `<MappingFolder>`             | Folder mapping/projection                                   |
| `<ValidationFolder>`          | Folder validation/domain validation helper                  |
| `<MappingLibrary>`            | Mapping library, ví dụ: AutoMapper, Mapster, manual mapping |
| `<MappingProfileBase>`        | Base class mapping profile nếu có                           |
| `<ValidationLibrary>`         | Validation library, ví dụ: FluentValidation                 |
| `<ValidatorBase>`             | Base validator type, ví dụ: `AbstractValidator<T>`          |
| `<MessageProvider>`           | Message key provider, ví dụ: `Messages<T>`                  |
| `<UnitOfWorkAbstraction>`     | Repository/unit-of-work abstraction                         |
| `<NotSearchableAttribute>`    | Attribute loại field khỏi search nếu có                     |
| `<ApiDesignRule>`             | Rule controller/API nếu có                                  |
| `<DependencyInjectionRule>`   | Rule DI/service nếu có                                      |
| `<RepositoryRule>`            | Rule repository/query nếu có                                |
| `<MappingRule>`               | Rule mapping nếu có                                         |
| `<EfCoreRule>`                | Rule entity/schema nếu có                                   |
| `<StyleAnalyzerRule>`         | Rule analyzer/style nếu có, ví dụ: StyleCop                 |
| `<DefaultLanguageForComment>` | Ngôn ngữ comment, ví dụ: tiếng Việt có dấu                  |

---

## 1. Quy ước đặt tên

| Thành phần              | Quy ước                                       | Ví dụ generic                        |
| ----------------------- | --------------------------------------------- | ------------------------------------ |
| Class, method, property | PascalCase                                    | `GetAsync`, `<Resource>`             |
| Private field           | camelCase                                     | `<resource>Service`                  |
| Interface               | Prefix `I`                                    | `I<Resource>Service`                 |
| Async method có I/O     | Suffix `Async`                                | `CreateAsync`, `GetAsync`            |
| Enum type               | PascalCase, số ít                             | `<Resource>Status`, `<Process>Step`  |
| Folder trong module     | Theo convention project, thường dùng số nhiều | `<RequestFolder>`, `<ServiceFolder>` |
| Route resource          | Theo API convention project                   | `<Resources>`                        |

### `this.` trong constructor

Dùng `this.field = field` khi field và parameter cùng tên:

private readonly I<Resource>Service resourceService;

public <Consumer>(I<Resource>Service resourceService)
{
this.resourceService = resourceService;
}

Không dùng `this.` trong thân method nếu không cần phân biệt với local variable.

---

## 2. Request và Parameters

Ranh giới giữa `Request` và `Parameters` là **mục đích sử dụng**, không phải access modifier.

|               | `Request`                                      | `Parameters`                                              |
| ------------- | ---------------------------------------------- | --------------------------------------------------------- |
| Phục vụ       | HTTP/API endpoint hoặc external input contract | Logic nội bộ hệ thống                                     |
| Được gọi từ   | Request pipeline/controller/endpoint           | Service, background job, event handler, internal use-case |
| Cú pháp       | `<Action><Resource>Request`                    | `<Action><Resource>Parameters`                            |
| Ví dụ generic | `Create<Resource>Request`                      | `Sync<Resource>Parameters`                                |

---

## 3. Request

Rules:

- Request dùng cho input từ API hoặc external caller.
- Property trong Request nên nullable hoặc có default value rõ ràng.
- Không dùng `required` keyword để ép input bắt buộc nếu project dùng validator.
- Required field phải được validate bằng `<ValidationLibrary>`.
- Validator đặt cùng file với Request nếu project convention yêu cầu.
- Mapping Request → Entity có thể đặt cùng file với Request nếu project convention yêu cầu.

Generic:

public class Create<Resource>Request
{
public string? Name { get; set; }
public Guid? ParentId { get; set; }
}

public class Create<Resource>RequestValidator
: <ValidatorBase><Create<Resource>Request>
{
public Create<Resource>RequestValidator()
{
RuleFor(x => x.Name)
.NotEmpty()
.WithMessage(<MessageProvider>.Required(x => x.Name));
}
}

public class Create<Resource>RequestMapper : <MappingProfileBase>
{
public Create<Resource>RequestMapper()
{
CreateMap<Create<Resource>Request, <Resource>>();
}
}

Nếu project không dùng profile-based mapping, thay phần mapper bằng convention tương ứng.

---

## 4. Parameters

`Parameters` dùng cho input nội bộ giữa service/use-case/background job/event handler.

Dùng `Parameters` khi:

- Method có từ 3 tham số trở lên.
- Danh sách tham số có khả năng mở rộng.
- Cần truyền một nhóm dữ liệu nội bộ có ý nghĩa nghiệp vụ.

Rules:

- Ưu tiên `sealed`.
- Ưu tiên `init` property để giữ immutability.
- Có thể dùng `required` nếu đây là internal contract và project cho phép.

public sealed class Sync<Resource>Parameters
{
public required Guid TenantId { get; init; }
public required DateTimeOffset SyncFrom { get; init; }
public int BatchSize { get; init; } = 100;
}

---

## 5. Base Class cho Request / Parameters

Chỉ tạo base class khi có **từ 2 class con trở lên** dùng chung field.

Cú pháp:

Base<Resource>Request
Base<Resource>Parameters

Ví dụ:

public abstract class Base<Resource>Request
{
public string? Name { get; set; }
public Guid? ParentId { get; set; }
}

public class Create<Resource>Request : Base<Resource>Request
{
}

public class Update<Resource>Request : Base<Resource>Request
{
}

Rules:

- Base class là `abstract`.
- Base class đặt cùng folder với các class con.
- Base class không có tiền tố action vì không đại diện cho một hành động cụ thể.
- Không tạo base class nếu chỉ có 1 class con.

---

## 6. Method Naming trong Service

Tên method mô tả **hành động nghiệp vụ**, không mô tả kiểu trả về hoặc công nghệ dùng bên trong.

Đúng:

Task<<Resource>Response?> GetActiveSettingAsync(
DateTimeOffset? effectiveAt = null,
CancellationToken cancellationToken = default);

Sai:

Task<<Resource>Response?> GetActiveSettingResponseAsync(...);
Task<List<<Resource>Response>> GetListAsync(...);
Task<<Resource>Response> SearchElasticAsync(...);

Rules:

- Async method có I/O bắt buộc có suffix `Async`.
- Method phục vụ API endpoint luôn trả về Response object, không trả entity thô.
- Không đặt tên theo kiểu trả về: tránh `Response`, `List`, `Dto` trong tên method nếu không phải nghiệp vụ.
- Không đặt tên theo công nghệ: tránh `Elastic`, `Sql`, `Redis` nếu đó chỉ là implementation detail.
- Danh sách chính của service dùng `SearchAsync`.
- Nếu có nhiều list trong cùng service, dùng `Search<Subject>Async`.

Ví dụ:

Task<<PaginationResponse><<Resource>Response>> SearchAsync(...);
Task<<PaginationResponse><<ChildResource>Response>> Search<ChildResource>Async(...);

---

## 7. Message Keys

Dùng `<MessageProvider>` để tạo message key hoặc message text theo convention project.

Không hard-code string lặp lại trong business logic hoặc validation.

Nếu project dùng convention, message key phải theo provider `Messages<T>`:

```text
Mes.<Resource>.<Action>.<Successfully|Failed>
Mes.<Resource>.<MessagesType>[.<Property>]
```

API success phải đi qua response wrapper/helper chuẩn, ví dụ `OkWrapper(data, Messages<Resource>.Search())`; error phải đi qua typed exception/middleware, không tự tạo anonymous response shape.

Generic:

<MessageProvider><<Resource>>.Create()
<MessageProvider><<Resource>>.Update()
<MessageProvider><<Resource>>.Delete()
<MessageProvider><<Resource>>.Search()
<MessageProvider><<Resource>>.Detail()

<MessageProvider><<Resource>>.NotFound()
<MessageProvider><<Resource>>.NotFound(x => x.Id)
<MessageProvider><<Resource>>.AlreadyExist(x => x.Code)
<MessageProvider><<Resource>>.Required(x => x.Name)
<MessageProvider><<Resource>>.Invalid(x => x.Status)
<MessageProvider><<Resource>>.Action("<CustomAction>")

Trong validation:

RuleFor(x => x.Name)
.NotEmpty()
.WithMessage(<MessageProvider><<Resource>>.Required(x => x.Name));

RuleFor(x => x.Code)
.Must(x => !unitOfWork.IsExisted<Resource>Code(x))
.WithMessage(<MessageProvider><<Resource>>.AlreadyExist(x => x.Code));

Nếu property không tồn tại trên Request nhưng cần validate property của entity liên quan, dùng string overload nếu project hỗ trợ:

<MessageProvider><<Resource>>.Invalid(nameof(<RelatedEntity>.<Property>));

Rules:

- Không hard-code message string.
- Không thêm method mới vào message provider nếu project đã có overload đủ dùng.
- Dùng custom action/message key chỉ khi message chuẩn không đáp ứng được.
- Không return raw `BadRequest("...")`, `Ok(new { message, data })` nếu project đã có wrapper/exception convention.
- Không dùng request DTO làm `<Resource>` nếu project convention dùng entity/resource sở hữu message.

---

## 8. XML Doc Comments

Comment viết bằng `<DefaultLanguageForComment>`, ngắn gọn, đủ nghĩa nghiệp vụ.

| Đối tượng                             | Bắt buộc                           | Nội dung                                             |
| ------------------------------------- | ---------------------------------- | ---------------------------------------------------- |
| Enum value                            | Có                                 | Ý nghĩa nghiệp vụ của từng value                     |
| Entity property mới                   | Có nếu property không self-evident | Ý nghĩa; ghi đơn vị nếu có                           |
| Public method trong service interface | Có                                 | Mục đích nghiệp vụ                                   |
| Controller action                     | Theo `<ApiDesignRule>`             | Mô tả API/action                                     |
| Implementation                        | Tùy chọn                           | Dùng `/// <inheritdoc/>` nếu interface đã có summary |

Ví dụ:

public enum <Process>Step
{
/// <summary>
/// Bước khởi tạo quy trình.
/// </summary>
Initialized = 1,

    /// <summary>
    /// Bước hoàn tất quy trình.
    /// </summary>
    Completed = 2,

}

public class <Resource> : <BaseEntity>
{
/// <summary>
/// Dung lượng đã sử dụng, đơn vị: MB.
/// </summary>
public double? UsedCapacity { get; set; }

    /// <summary>
    /// Thời gian hiệu lực, đơn vị: minutes.
    /// </summary>
    public int ValidityDuration { get; set; }

}

public interface I<Resource>Service
{
/// <summary>
/// Lấy cấu hình đang có hiệu lực tại thời điểm chỉ định.
/// </summary>
Task<<Resource>SettingResponse?> GetActiveSettingAsync(
DateTimeOffset? effectiveAt = null,
CancellationToken cancellationToken = default);
}

internal class <Resource>Service : I<Resource>Service
{
/// <inheritdoc/>
public async Task<<Resource>SettingResponse?> GetActiveSettingAsync(...)
{
// ...
}
}

---

## 9. Validation Rules

Nếu project dùng `<ValidationLibrary>`, áp dụng rules sau:

- Validator đặt cùng file với Request nếu project convention yêu cầu.
- Tất cả property trong Request nên nullable, kể cả value type.
- Required input validate bằng `NotEmpty()` hoặc rule tương ứng.
- Không dùng nullable/non-nullable type để thay thế validation rule.
- Không khai báo cascade mode lặp lại nếu project đã cấu hình global cascade mode.
- Dùng `Include(new BaseValidator(...))` để tái sử dụng validator của base request nếu có.
- Message dùng `<MessageProvider>`, không hard-code string.
- Logic `.Must()` phức tạp phải tách thành private static method trong cùng validator.

Ví dụ:

public class Create<Resource>RequestValidator
: <ValidatorBase><Create<Resource>Request>
{
public Create<Resource>RequestValidator(<UnitOfWorkAbstraction> unitOfWork)
{
Include(new Base<Resource>RequestValidator(unitOfWork));

        RuleFor(x => x.Code)
            .NotEmpty()
            .WithMessage(<MessageProvider><<Resource>>.Required(x => x.Code))
            .MaximumLength(256)
            .WithMessage(<MessageProvider><<Resource>>.OverLength(x => x.Code))
            .Must(x => !unitOfWork.IsExisted<Resource>Code(x))
            .WithMessage(<MessageProvider><<Resource>>.AlreadyExist(x => x.Code));
    }

}

Tách `.Must()` phức tạp:

RuleFor(x => x.AffixValue)
.NotEmpty()
.WithMessage(<MessageProvider><<Resource>>.Required(x => x.AffixValue))
.Must(IsValidAffixValueLength)
.WithMessage(<MessageProvider><<Resource>>.OverLength(x => x.AffixValue));

private static bool IsValidAffixValueLength(
Create<Resource>Request request,
string? affixValue)
{
return !string.IsNullOrEmpty(affixValue)
&& affixValue.Length <= (request.CodeLength == 6 ? 3 : 4);
}

Tránh:

RuleFor(x => x.AffixValue)
.Must((request, value) =>
{
if (string.IsNullOrEmpty(value))
{
return false;
}

        return value.Length <= (request.CodeLength == 6 ? 3 : 4);
    });

---

## 10. Tổ chức thư mục trong Module

Generic structure:

<Resource>/
├── <EntityFolder>/
├── <RequestFolder>/
│ ├── Base<Resource>Request.cs
│ ├── Create<Resource>Request.cs
│ ├── Update<Resource>Request.cs
│ └── Delete<Resource>Request.cs
├── <ParameterFolder>/
│ └── Sync<Resource>Parameters.cs
├── <ResponseFolder>/
├── <ServiceFolder>/
├── <MappingFolder>/
├── <ValidationFolder>/
└── ...

Rules:

- Folder name theo convention project, thường dùng số nhiều.
- Không gộp Request và Parameters chung một folder.
- Base class đặt cùng folder với subclass.
- Request → Entity mapping có thể đặt cùng file với Request.
- Entity → Response mapping có thể đặt trong `<MappingFolder>` hoặc cùng Response tùy `<MappingRule>`.
- Domain validation/query helper đặt trong `<ValidationFolder>` nếu project có convention này.

---

## 11. Quy tắc 1 file — 1 class

Mỗi class Request, Response, hoặc Parameters phải nằm trong file riêng.

| Loại       | Quy tắc                     |
| ---------- | --------------------------- |
| Request    | 1 file / 1 Request class    |
| Response   | 1 file / 1 Response class   |
| Parameters | 1 file / 1 Parameters class |

Ngoại lệ được phép nếu project binding cho phép:

- Validator đặt cùng file với Request.
- Mapping profile/request mapper đặt cùng file với Request.
- Mapping profile response đặt cùng file với Response nếu `<MappingRule>` cho phép.

Không có ngoại lệ cho Parameters trừ khi project convention nói rõ.

Sai:

// RedeemParameters.cs
public sealed class Create<Resource>BatchParameters
{
}

public sealed class Redeem<Resource>Parameters
{
}

public sealed class Redeem<Resource>Result
{
}

Đúng:

<ParameterFolder>/Create<Resource>BatchParameters.cs
<ParameterFolder>/Redeem<Resource>Parameters.cs
<ResponseFolder>/Redeem<Resource>Result.cs

---

## 12. Braces Rule

Luôn dùng braces cho `if`, `else`, `for`, `foreach`, `while`, `do`.

Đúng:

if (isValid)
{
return;
}

Sai:

if (isValid)
return;

---

## 13. Member Ordering

Khi thêm member mới vào class, tuân thủ thứ tự member của project để tránh vi phạm analyzer/style rule.

Generic order:

const/static readonly fields
→ instance fields
→ constructor
→ public static methods
→ public instance methods
→ protected methods
→ private static helpers
→ private instance helpers

Với service class:

internal class <Resource>Service : I<Resource>Service
{
private static readonly string DefaultCodePrefix = "RES";

    private readonly <UnitOfWorkAbstraction> unitOfWork;

    public <Resource>Service(<UnitOfWorkAbstraction> unitOfWork)
    {
        this.unitOfWork = unitOfWork;
    }

    public async Task<<Resource>Response> GetAsync(
        Guid id,
        CancellationToken cancellationToken = default)
    {
        // ...
    }

    private static bool IsValidStatus(<Resource>Status status)
    {
        // ...
    }

    private async Task ValidateAsync(
        Guid id,
        CancellationToken cancellationToken)
    {
        // ...
    }

}

---

## 14. Things to Avoid

| Rule                                                                                         | Vì sao                                                   |
| -------------------------------------------------------------------------------------------- | -------------------------------------------------------- |
| Hard-code library như AutoMapper, FluentValidation nếu project khác có thể dùng library khác | Mỗi project có stack khác nhau                           |
| Hard-code `Messages<T>` nếu project khác dùng message provider khác                          | Message convention cần bind theo project                 |
| Gộp Request và Parameters vào cùng folder                                                    | Hai loại phục vụ mục đích khác nhau                      |
| Dùng `required` trong Request để thay validation                                             | Validation phải tập trung ở validator                    |
| Dùng entity thô làm return type cho service method phục vụ API                               | API contract phải đi qua Response                        |
| Đặt method theo kiểu trả về như `GetResponseAsync`                                           | Tên method phải mô tả nghiệp vụ                          |
| Đặt method theo công nghệ như `SearchElasticAsync`                                           | Lộ implementation detail                                 |
| Hard-code message string trong validation/business logic                                     | Khó maintain và không nhất quán localization/message key |
| Inline lambda phức tạp trong `.Must()`                                                       | Khó đọc, khó test, khó reuse                             |
| Đặt nhiều Request/Response/Parameters trong cùng một file                                    | Khó maintain và vi phạm convention                       |
| Bỏ braces cho block một dòng                                                                 | Dễ lỗi khi thêm logic                                    |
| Thêm static member sau instance member nếu analyzer cấm                                      | Dễ vi phạm style rule                                    |
