name: message-convention
description: Quy ước message/response/error bắt buộc cho API, service, validation và exception. Load khi tạo/sửa controller endpoint, response wrapper, service throw exception, validator WithMessage, business error, success/error message, Messages`<T>`, message key, localization key, hoặc khi review tránh hard-code/trả message sai cấu trúc.

# Message / Response / Error Convention

Skill này đảm bảo mọi success/error/validation message đi đúng cấu trúc project, không trả raw string tùy ý.

Reference mẫu: `D:\optimized\sb\be-booking\src\Infrastructure\Facades\Definitions\Messages.cs`, `Core\Common\Exceptions\ResultWrapper.cs`, `Web\Controllers\BaseController.cs`.

---

## 1. Rule Bắt Buộc

- Không hard-code message string trong controller/service/validator nếu project đã có message provider.
- Không tự tạo response shape mới nếu project đã có `SuccessResultWrapper<T>`/`ErrorResultWrapper` hoặc wrapper tương đương.
- Không return `BadRequest(...)`, `NotFound(...)`, object lỗi custom trong controller nếu project dùng typed exception + middleware/wrapper.
- Success message dùng helper theo action/resource: `Messages<TEntity>.Create()`, `Update()`, `Delete()`, `Search()`, `Detail()`, `Action(...)`.
- Error/business message dùng `Messages<TEntity>.<MessageType>()` hoặc overload theo property; không viết text tiếng Việt/Anh trực tiếp trừ khi project hiện tại cho phép rõ.
- Validator message dùng `.WithMessage(Messages<TEntity>.<Rule>(...))` hoặc extension message chuẩn của project.
- Nếu cần message mới, ưu tiên dùng overload/method hiện có; chỉ thêm message type/action mới khi thật sự thiếu và phải bám format provider.

---

## 2. Project Binding

Khi repo, convention là:

| Concern            | Convention                                                                                                                                                    |
| ------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Message provider   | `Infrastructure.Facades.Definitions.Messages<T>`                                                                                                            |
| Message prefix     | `Mes`                                                                                                                                                       |
| Message delimiter  | `.`                                                                                                                                                         |
| Resource name      | Entity type name hoặc`[MessageDisplay("...")]`                                                                                                             |
| Success suffix     | `Successfully`                                                                                                                                              |
| Fail suffix        | `Failed`                                                                                                                                                    |
| Success wrapper    | `SuccessResultWrapper<TData>`                                                                                                                               |
| Error wrapper      | `ErrorResultWrapper`                                                                                                                                        |
| Controller helper  | `OkWrapper`, `CreatedWrapper`, `AcceptedWrapper` trong `BaseController`                                                                               |
| Business exception | `BadRequestException`, `InternalServerException`, `LockedException`, `ServiceUnavailableException`, `ForbiddenException`, `UnAuthorizedException` |
| Validation message | `.WithMessage(Messages<TEntity>.<Rule>(...))` hoặc `ValidatorMessageExtention`                                                                           |

Message key format:

```text
Mes.<Resource>.<Action>.<Successfully|Failed>
Mes.<Resource>.<MessagesType>[.<Property>]
Mes.<Resource>.<CustomAction>[.<Successfully|Failed>]
```

Ví dụ:

```csharp
Messages<Creative>.Create();                  // Mes.Creative.Create.Successfully
Messages<Creative>.Update(false);             // Mes.Creative.Update.Failed
Messages<Creative>.Search();                  // Mes.Creative.Search.Successfully
Messages<Creative>.Detail();                  // Mes.Creative.ViewDetail.Successfully
Messages<Creative>.Action("Approve", true);   // Mes.Creative.Approve.Successfully
Messages<Creative>.NotFound();                // Mes.Creative.NotFound
Messages<Creative>.Required(x => x.Name);     // Mes.Creative.Required.Name
```

---

## 3. Controller Success Response

Controller phải dùng helper/wrapper chuẩn:

```csharp
public async Task<ActionResult<SuccessResultWrapper<TResponse>>> GetAsync(
    Guid id,
    CancellationToken cancellationToken)
    => OkWrapper(await service.GetAsync(id, cancellationToken), Messages<TEntity>.Detail());
```

Rules:

- Return type dùng `ActionResult<SuccessResultWrapper<TResponse>>` nếu project đang dùng wrapper.
- `OkWrapper(data, message)` cho success 200; `CreatedWrapper(uri, data, message)` cho created nếu project dùng; `AcceptedWrapper(data, message)` cho accepted.
- List/search message dùng `Messages<TEntity>.Search()` hoặc `List()` theo controller mẫu gần nhất.
- Detail/get-by-id dùng `Messages<TEntity>.Detail()`.
- Create/update/delete dùng `Messages<TEntity>.Create()/Update()/Delete()`.
- Custom action như Approve/Reject/Login dùng `Messages<TEntity>.Action("<Action>", true)` hoặc constant action hiện có.

Không làm:

```csharp
return Ok(new { message = "Thành công", data });
return Ok(data);
return BadRequest("Không tìm thấy");
```

---

## 4. Service / Business Error

Service/use-case throw typed exception với message provider:

```csharp
throw new BadRequestException(Messages<TEntity>.NotFound());
throw new BadRequestException(Messages<TEntity>.AlreadyExist(x => x.Code));
throw new InternalServerException(Messages<TEntity>.Update(false), ex);
```

Rules:

- Not found: `Messages<TEntity>.NotFound()` hoặc property overload.
- Invalid input/business state: `Invalid`, `NotAllowed`, `Blocked`, `WasUsed`, `NotEnough`, `Expired` tùy rule.
- Persistence/external failure trong catch: dùng action fail, ví dụ `Messages<TEntity>.Create(false)`, `Update(false)`, `Delete(false)`.
- Không catch rồi throw raw text khác cấu trúc.
- Không dùng success message cho error và ngược lại.

---

## 5. Validation Message

Validator phải dùng message provider/extension chuẩn:

```csharp
RuleFor(x => x.Name)
    .NotEmpty()
    .WithMessage(Messages<TEntity>.Required(x => x.Name));

RuleFor(x => x.Code)
    .MaximumLength(50)
    .WithMessage(Messages<TEntity>.OverLength(x => x.Code));
```

Rules:

- Required/length/format/duplicate dùng `Messages<TEntity>` hoặc extension hiện có.
- Nếu validator thuộc request nhưng resource message thuộc entity, dùng entity làm generic type, không dùng request type nếu project convention đang làm vậy.
- Collection duplicate/phone/password/file validation phải kiểm tra `ValidatorExtension`/`ValidatorMessageExtention` trước khi tự viết message.

---

## 6. Resource Name Và MessageDisplay

`Messages<T>` lấy resource từ entity type name hoặc `[MessageDisplay("...")]`.

Rules:

- Nếu entity/resource cần message key khác class name, dùng `MessageDisplayAttribute` theo convention hiện có.
- Không đổi tên class/entity chỉ để đổi message key.
- Không hard-code `Mes.<Resource>...` ở call site; dùng `Messages<T>` để sinh key.

---

## 7. Review Checklist

- [ ] Controller response dùng wrapper/helper chuẩn.
- [ ] Controller success message dùng `Messages<TEntity>` đúng action.
- [ ] Service/business error throw typed exception đúng convention.
- [ ] Error message dùng `Messages<TEntity>`/message provider, không raw string.
- [ ] Validator `.WithMessage(...)` dùng provider/extension chuẩn.
- [ ] Không tự tạo response/error object shape mới.
- [ ] Không trộn raw `BadRequest/NotFound` với typed exception pattern.
- [ ] Message resource generic type đúng entity/resource sở hữu message.
- [ ] Custom action message dùng `Action(...)` hoặc constant action hiện có.
- [ ] Nếu thêm message method/type mới, đã kiểm tra provider hiện có không đủ và format vẫn là `Mes.<Resource>...`.

---

## 8. Things To Avoid

| Tránh                                                              | Vì sao                                           |
| ------------------------------------------------------------------- | ------------------------------------------------- |
| Hard-code`"Tạo thành công"`, `"Not found"`                   | Lệch localization/message-key convention         |
| Return anonymous`{ message, data }`                               | Phá API response structure                       |
| Throw exception raw text trong service                              | Error wrapper/middleware không còn đồng nhất |
| Dùng request type trong`Messages<T>` khi convention dùng entity | Message key sai resource                          |
| Thêm message provider mới song song                               | Dễ phân mảnh message system                    |
| Dùng sai action, ví dụ search trả`Create()`                   | Client nhận message key sai nghiệp vụ          |
