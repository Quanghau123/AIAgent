# Phụ lục Code API Design (ví dụ & mục mở rộng)

> Phụ lục tách ra từ `skills/code-api-design/SKILL.md` để phần bắt buộc nằm gọn trong giới hạn 24.000 byte mà Antigravity nạp. Nội dung giữ nguyên, không rút gọn.

## 5. Tổ chức controller lớn

Nếu controller lớn và project cho phép partial/split-by-concern, có thể tách theo concern.

Controllers/<Resources>/
├── <Resources>Controller.cs # constructor + primary CRUD
├── <ConcernA>.<Resources>Controller.cs # concern A endpoints
├── <ConcernB>.<Resources>Controller.cs # concern B endpoints
└── <ConcernC>.<Resources>Controller.cs # concern C endpoints

Tất cả partial file phải dùng chung khai báo class:

public partial class <Resources>Controller : <BaseController>
{
}

Rule:

- Dùng partial class chỉ khi project đang dùng hoặc cho phép pattern này.
- File chính nên chứa constructor và endpoint CRUD chính nếu project không có convention khác.
- File phụ nên đặt tên theo concern nghiệp vụ, không đặt theo kỹ thuật.
- Không tách quá nhỏ nếu controller vẫn đơn giản.
- Không nhồi quá nhiều endpoint không liên quan vào cùng controller.

Nếu project không dùng partial class:

- Tách theo controller nhỏ hơn hoặc handler/use case theo convention hiện có.
- Không tự áp partial nếu repo không dùng pattern này.

---

## 6. Inject dependency qua constructor

Inject abstraction/interface nếu project dùng DI.

public partial class <Resources>Controller : <BaseController>
{
private readonly <IResourceService> resourceService;
private readonly <IOtherService> otherService;

    public <Resources>Controller(
        <IResourceService> resourceService,
        <IOtherService> otherService)
    {
        this.resourceService = resourceService;
        this.otherService = otherService;
    }

}

Rule:

- Inject service/use case/application handler, không inject repository/ORM context trực tiếp nếu project cấm.
- Không inject service của module khác vào controller nếu project quy định controller chỉ gọi main service của module.
- Dùng `this.` trong constructor nếu convention project yêu cầu hoặc khi field trùng tên parameter.
- Không inject concrete class nếu project dùng abstraction.
- Không inject dependency chỉ dùng cho business logic nếu logic đó nên nằm ở service/use case layer.
- Nếu endpoint chỉ cần gọi một service method, controller không nên tự orchestration nhiều service.

---

## 9. Validation

Tất cả request/input từ client phải được validate theo validation pattern của project.

Nếu project dùng validator class:

public class <CreateResourceRequestValidator> : <ValidatorBase><<CreateResourceRequest>>
{
public <CreateResourceRequestValidator>()
{
// validation rules
}
}

Rule:

- Validator đặt cùng file hay tách file phải theo convention repo.
- Không bỏ qua validator cho request mới nếu project yêu cầu validator.
- Business validation có cần database/external lookup nên đặt ở service/use case/domain layer nếu repo quy định như vậy.
- Không nhét validation nghiệp vụ phức tạp vào controller.
- Request validation nên xử lý shape/input format; business validation nên xử lý rule nghiệp vụ.
- Error message phải theo convention error/message/localization hiện có.

---

## 11. Idempotency và Retry-sensitive Endpoints

Không phải mọi endpoint đều cần idempotency key.

Nên cân nhắc idempotency cho các endpoint:

- create có thể bị client retry
- payment-like / submit-like / import-like action
- action gọi external system có nguy cơ duplicate side effect

Không nhất thiết dùng idempotency cho:

- read-only endpoint
- update đã có target resource rõ ràng và semantics an toàn
- action nội bộ không có duplicate-risk đáng kể

Rule:

- Nếu duplicate request có thể gây side effect nghiêm trọng, API design phải nói rõ idempotency xử lý ở đâu: HTTP layer, service layer, hay downstream integration.

---

## 12. Concurrency qua HTTP Contract

Nếu project cần bảo vệ concurrent update ở API level, có thể cân nhắc:

- ETag / `If-Match`
- version field trong request
- hidden concurrency token do service layer kiểm soát

Không có một cách đúng cho mọi project:

- Public REST API có thể hợp với ETag hơn.
- Internal API/service-to-service đôi khi dùng version field đơn giản hơn.
- Có project xử lý hoàn toàn ở service/domain layer và không lộ token ra client.

Rule:

- Nếu API có concurrency contract, phải nhất quán giữa response, update request, và error handling khi conflict.

---

## 13. Correlation / Trace Context

Với API production, nên có cách trace request xuyên qua service/integration.

Không bắt buộc mọi repo phải tự xử lý ngay trong controller, nhưng contract vận hành nên xác định một trong các hướng:

- middleware tự sinh correlation id / trace id
- forward header có sẵn từ gateway
- dùng tracing/telemetry framework của stack

Controller thường không cần tự viết logic này nếu middleware/framework đã lo.

---

## 14. CRUD Action Examples

### Create

/// <summary>
/// Tạo mới <tên resource>.
/// </summary>
[HttpPost]
[<AuthorizationAttribute>(<authorization-args>)]
public async Task<ActionResult<SuccessWrapper<ResourceResponse>> CreateAsync(
[<BindingSource>] <CreateResourceRequest> request,
CancellationToken cancellationToken)
{
return <OkOrCreatedHelper>(
await resourceService.CreateAsync(request, cancellationToken),
<MessageHelper>.<CreateMessage>());
}

Notes:

- Dùng `<OkHelper>` hoặc `<CreatedHelper>` theo convention project.
- Nếu tạo resource mới và project dùng `201 Created`, dùng created helper.
- Nếu project chuẩn hóa mọi success về `200 OK`, dùng ok helper.

### Update

/// <summary>
/// Cập nhật <tên resource>.
/// </summary>
[HttpPut("{id:guid}")]
[<AuthorizationAttribute>(<authorization-args>)]
public async Task<ActionResult<SuccessWrapper<ResourceResponse>> UpdateAsync(
[FromRoute] Guid id,
[<BindingSource>] <UpdateResourceRequest> request,
CancellationToken cancellationToken)
{
return <OkHelper>(
await resourceService.UpdateAsync(id, request, cancellationToken),
<MessageHelper>.<UpdateMessage>());
}

Notes:

- Route constraint như `guid`, `int`, `long`, `slug` phải theo id type thực tế.
- Không lấy id từ body nếu route đã có id, trừ khi project có convention khác.

### Search

/// <summary>
/// Tìm kiếm danh sách <tên resource>.
/// </summary>
[HttpGet]
[<AuthorizationAttribute>(<authorization-args>)]
public async Task<ActionResult<SuccessWrapper<PaginationResponse<ResourceResponse>>> SearchAsync(
[FromQuery] <SearchResourceRequest> request,
CancellationToken cancellationToken)
{
return <OkHelper>(
await resourceService.SearchAsync(request, cancellationToken),
<MessageHelper>.<SearchMessage>());
}

Notes:

- List endpoint nên hỗ trợ pagination nếu dữ liệu có thể lớn.
- Search/filter/sort phải theo convention query request hiện có.

### Detail

/// <summary>
/// Lấy chi tiết <tên resource>.
/// </summary>
[HttpGet("{id:guid}")]
[<AuthorizationAttribute>(<authorization-args>)]
public async Task<ActionResult<SuccessWrapper<ResourceResponse>> GetAsync(
[FromRoute] Guid id,
CancellationToken cancellationToken)
{
return <OkHelper>(
await resourceService.GetAsync(id, cancellationToken),
<MessageHelper>.<DetailMessage>());
}

Notes:

- Dùng `GetAsync` hoặc tên detail method theo convention project.
- Không gọi trực tiếp repository trong controller để lấy detail.

### Delete

/// <summary>
/// Xóa <tên resource>.
/// </summary>
[HttpDelete("{id:guid}")]
[<AuthorizationAttribute>(<authorization-args>)]
public async Task<ActionResult<SuccessWrapper<ResourceResponse>> DeleteAsync(
[FromRoute] Guid id,
CancellationToken cancellationToken)
{
return <OkHelper>(
await resourceService.DeleteAsync(id, cancellationToken),
<MessageHelper>.<DeleteMessage>());
}

Notes:

- Nếu project dùng soft delete, service xử lý soft delete; controller không cần biết chi tiết.
- Nếu project không dùng HTTP DELETE mà dùng POST action, theo convention hiện có.

### Bulk delete / Delete range

/// <summary>
/// Xóa nhiều <tên resource>.
/// </summary>
[HttpPost("<BulkDeleteRoute>")]
[<AuthorizationAttribute>(<authorization-args>)]
public async Task<ActionResult<SuccessWrapper<BulkActionResponse>>> DeleteRangeAsync(
[<BindingSource>] <DeleteManyResourcesRequest> request,
CancellationToken cancellationToken)
{
return <OkHelper>(
await resourceService.DeleteRangeAsync(request, cancellationToken),
<MessageHelper>.<DeleteMessage>());
}

Notes:

- Bulk action route phải theo convention project.
- Request phải validate danh sách id/input.
- Service xử lý permission và business rule nếu có.

### Custom action

/// <summary>
/// <Mô tả hành động tùy chỉnh>.
/// </summary>
[HttpPost("<ActionName>")]
[<AuthorizationAttribute>(<authorization-args>)]
public async Task<ActionResult<SuccessWrapper<ActionResponse>>> <ActionName>Async(
[<BindingSource>] <ActionRequest> request,
CancellationToken cancellationToken)
{
return <OkHelper>(
await resourceService.<ActionName>Async(request, cancellationToken),
<MessageHelper>.<ActionMessage>());
}

Rule:

- Custom action nên dùng động từ nghiệp vụ rõ ràng.
- Không dùng custom action nếu CRUD route chuẩn đã đủ nghĩa.
- Route custom action phải nhất quán về casing với project.

---

## 18. Current User / Context

Nếu feature cần current user:

- Controller không nên tự xử lý logic current user nếu project quy định service/use case xử lý.
- Service/use case lấy current user từ abstraction/context hiện có.
- Không tin `userId`, `customerId`, `tenantId`, `ownerId` từ body/query nếu endpoint đại diện cho “me/current user”.
- Route kiểu `me`, `profile`, `current` phải theo convention hiện có.

Pattern placeholder:

/// <summary>
/// Lấy thông tin <resource> của người dùng hiện tại.
/// </summary>
[HttpGet("Me/<Resources>")]
[<AuthorizationAttribute>(<authorization-args>)]
public async Task<ActionResult<SuccessWrapper<ResourceResponse>> GetMyResourceAsync(
CancellationToken cancellationToken)
{
return <OkHelper>(
await resourceService.GetMyResourceAsync(cancellationToken),
<MessageHelper>.<DetailMessage>());
}

Rule:

- Controller không truyền user id từ client cho service nếu service có thể lấy từ current user context.
- Nếu route có `{userId}` hoặc `{customerId}`, phải xác định đó là admin endpoint hay self-service endpoint.
- Self-service endpoint nên dùng current user context.

---

## 19. XML Doc / API Comments

Nếu project yêu cầu XML doc/comment cho public action, tất cả public action phải có comment.

/// <summary>
/// <Mô tả ngắn gọn hành động bằng ngôn ngữ chuẩn của team>.
/// </summary>
[HttpGet]
public async Task<ActionResult<SuccessWrapper<PaginationResponse<ResourceResponse>>> SearchAsync(
[FromQuery] <SearchResourceRequest> request,
CancellationToken cancellationToken)
{
return <OkHelper>(
await resourceService.SearchAsync(request, cancellationToken),
<MessageHelper>.<SearchMessage>());
}

Rule:

- Comment mô tả nghiệp vụ, không lặp lại code.
- Ngôn ngữ comment theo convention team/project.
- Nếu project yêu cầu tiếng Việt có dấu, viết tiếng Việt có dấu.
- Nếu project yêu cầu tiếng Anh, viết tiếng Anh.
- Không bỏ comment nếu linter/build yêu cầu.
- Custom action nên có summary rõ actor làm gì và kết quả gì.

Controller insertion safety:

- Insert action at an existing action boundary, never between `/// <summary>`, attributes, method signature and method body.
- After editing, inspect the surrounding action before and after the inserted block.
- Build or run analyzer when XML doc warnings are possible; a new warning in the touched controller is a blocker unless explained.
- For large controllers, prefer placing the new action near the most similar endpoint by route/verb and keeping region/order convention if present.
---

## 20. Full Generic Example

// <path/to/controllers>/<Resources>/<Resources>Controller.cs

public class <Resources>Controller : <BaseController>
{
private readonly <IResourceService> resourceService;

    public <Resources>Controller(<IResourceService> resourceService)
    {
        this.resourceService = resourceService;
    }

    /// <summary>
    /// Tạo mới <tên resource>.
    /// </summary>
    [HttpPost]
    [<AuthorizationAttribute>(<authorization-args-for-create>)]
    public async Task<ActionResult<SuccessWrapper<ResourceResponse>> CreateAsync(
        [<BindingSource>] <CreateResourceRequest> request,
        CancellationToken cancellationToken)
    {
        return <OkOrCreatedHelper>(
            await resourceService.CreateAsync(request, cancellationToken),
            <MessageHelper>.<CreateMessage>());
    }

    /// <summary>
    /// Tìm kiếm danh sách <tên resource>.
    /// </summary>
    [HttpGet]
    [<AuthorizationAttribute>(<authorization-args-for-view>)]
    public async Task<ActionResult<SuccessWrapper<PaginationResponse<ResourceResponse>>> SearchAsync(
        [FromQuery] <SearchResourceRequest> request,
        CancellationToken cancellationToken)
    {
        return <OkHelper>(
            await resourceService.SearchAsync(request, cancellationToken),
            <MessageHelper>.<SearchMessage>());
    }

    /// <summary>
    /// Lấy chi tiết <tên resource>.
    /// </summary>
    [HttpGet("{id:guid}")]
    [<AuthorizationAttribute>(<authorization-args-for-detail>)]
    public async Task<ActionResult<SuccessWrapper<ResourceResponse>> GetAsync(
        [FromRoute] Guid id,
        CancellationToken cancellationToken)
    {
        return <OkHelper>(
            await resourceService.GetAsync(id, cancellationToken),
            <MessageHelper>.<DetailMessage>());
    }

    /// <summary>
    /// Cập nhật <tên resource>.
    /// </summary>
    [HttpPut("{id:guid}")]
    [<AuthorizationAttribute>(<authorization-args-for-update>)]
    public async Task<ActionResult<SuccessWrapper<ResourceResponse>> UpdateAsync(
        [FromRoute] Guid id,
        [<BindingSource>] <UpdateResourceRequest> request,
        CancellationToken cancellationToken)
    {
        return <OkHelper>(
            await resourceService.UpdateAsync(id, request, cancellationToken),
            <MessageHelper>.<UpdateMessage>());
    }

    /// <summary>
    /// Xóa nhiều <tên resource>.
    /// </summary>
    [HttpPost("<BulkDeleteRoute>")]
    [<AuthorizationAttribute>(<authorization-args-for-delete>)]
    public async Task<ActionResult<SuccessWrapper<BulkActionResponse>>> DeleteRangeAsync(
        [<BindingSource>] <DeleteManyResourcesRequest> request,
        CancellationToken cancellationToken)
    {
        return <OkHelper>(
            await resourceService.DeleteRangeAsync(request, cancellationToken),
            <MessageHelper>.<DeleteMessage>());
    }

}

---

## 8. Request Binding

Binding attribute phải theo framework/convention hiện tại.

| Attribute / Source | Khi dùng                                     | Ví dụ placeholder                 |
| ------------------ | -------------------------------------------- | --------------------------------- |
| `[FromForm]`       | File upload hoặc multipart form data         | `<CreateResourceRequest>` có file |
| `[FromBody]`       | JSON body                                    | `<UpdateResourceRequest>`         |
| `[FromRoute]`      | URL path parameter                           | `<id>`                            |
| `[FromQuery]`      | Query string/filter/search/pagination        | `<QueryRequest>`                  |
| Không attribute    | Khi framework infer đúng và project cho phép | Body đơn giản                     |

Rule:

- File upload hoặc multipart form data nên dùng binding source phù hợp với framework.
- JSON body nên dùng body binding theo convention project.
- Route id phải lấy từ route, không lấy từ body nếu route đã chứa id.
- Query/filter/search/pagination phải lấy từ query string nếu project theo REST-style.
- Không để client truyền field nhạy cảm như current user id, tenant id, owner id nếu field đó phải lấy từ token/context.
- Không tạo request body cho `GET` nếu project không cho phép hoặc framework không hỗ trợ tốt.

### List endpoint request

Pattern thường gặp:

[HttpGet]
public async Task<ActionResult<WrappedPaginationResponse>> SearchAsync(
[FromQuery] <QueryRequest> request,
CancellationToken cancellationToken)
{
return <OkHelper>(
await resourceService.SearchAsync(request, cancellationToken),
<MessageHelper>.<SearchMessage>());
}

Rule:

- Dùng query container generic nếu module không có filter riêng.
- Dùng `<Resource>SearchRequest` nếu module cần filter riêng.
- Request search nên giữ pagination/sort/search chung nếu project có base query model.
- Không tạo filter model mới nếu đã có convention reuse.
- Không đưa business rule phức tạp vào query request object.

---

## 10. Error Contract

Không phải project nào cũng dùng cùng một error shape, nhưng API phải có contract lỗi nhất quán.

Các hướng thường gặp:

- `ProblemDetails`
- wrapper error object riêng của project
- domain result/error envelope đã chuẩn hóa

Rules:

- Controller không tự dựng nhiều kiểu error response khác nhau cho các endpoint tương tự.
- Nếu project đã có exception middleware/filter, controller nên để middleware map lỗi.
- Nếu project public API cần bám chuẩn HTTP rõ hơn, `ProblemDetails` thường là lựa chọn tốt.
- Nếu project nội bộ đã có wrapper chuẩn và ecosystem đang dùng ổn định, không cần ép đổi chỉ vì “chuẩn hơn”.

---

## 11. Response Wrappers

Nếu project có response wrapper, luôn dùng helper/wrapper chuẩn.

Pattern placeholder:

return <OkHelper>(data, message);
return <CreatedHelper>(uri, data, message);
return <AcceptedHelper>(data, message);

Response shape placeholder:

{
"message": "<success message>",
"data": {}
}

Rule:

- Không return raw response nếu project bắt buộc wrapper.
- Không tự tạo response shape mới.
- Không return `BadRequest(...)`, `NotFound(...)` thủ công nếu project dùng exception/result middleware.
- Message phải theo message/localization pattern hiện có.
- Nếu project dùng `Messages<T>`, controller success phải truyền message provider vào wrapper/helper, ví dụ `OkWrapper(data, Messages<TEntity>.Search())`; không truyền raw string.
- Nếu project dùng `SuccessResultWrapper<T>`, return type phải theo wrapper contract; không trả `ActionResult<TResponse>` raw trừ khi controller mẫu gần nhất làm vậy.
- Nếu project không có wrapper, trả response theo convention controller tương tự.
- Nếu response là paginated list, dùng pagination wrapper/model hiện có.
- Nếu success không cần data, dùng wrapper/no-content theo convention project.

---

## 12. Error Handling

Controller không nên tự xử lý business error nếu project có error middleware/result pattern.

Pattern project có thể là:

throw new <BusinessException>("<message-or-key>");

hoặc:

return <ResultFailurePattern>;

hoặc framework-native response nếu project đang dùng:

return BadRequest(...);

Rule:

- Chỉ dùng error pattern đang tồn tại trong project.
- Không trộn typed exception, result pattern, và raw `BadRequest` nếu project không làm vậy.
- Business error nên được phát sinh ở service/use case/domain layer.
- Nếu project dùng typed exception + `Messages<T>`, service phải throw `BadRequestException(Messages<TEntity>.NotFound())`, `InternalServerException(Messages<TEntity>.Update(false), ex)` hoặc pattern tương đương; không throw raw text.
- Controller chỉ map result sang response nếu đó là convention project.
- Không catch exception trong controller nếu middleware/filter đã xử lý tập trung.

---
