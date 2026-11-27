---
name: code-api-design
description: "Design API and controller patterns for routing, binding, authorization, responses, and organization."
---

Dưới đây là **file hoàn chỉnh** đã chỉnh theo hướng dùng chung cho nhiều dự án, nhưng vẫn giữ khuôn mẫu thiết kế controller/API tốt từ file gốc. Phần hard-code tên file, tên hàm, tên service, tên domain, permission, message helper đã được chuyển thành placeholder hoặc đưa vào `Project Binding Section`.

# Thiết kế API / Controller Pattern

> Khi API có success/error message, response wrapper hoặc exception contract, đọc thêm `skills/ops-message-convention/SKILL.md` trước khi code. Message phải dùng provider/wrapper chuẩn, không hard-code hoặc tự tạo response shape.

## 0. Mục tiêu

File này hướng dẫn cách thiết kế API/controller thống nhất trong project.

Nguyên tắc chính:

- API/controller là **thin orchestrator**.
- API/controller chỉ nhận request, gọi đúng service/use case/application handler phù hợp, và trả response theo chuẩn project.
- Không đặt business logic, data access, hoặc rule nghiệp vụ phức tạp trong controller.
- Tên class, tên method, route, request, response, permission, message phải theo convention của project hiện tại.

> Các tên trong ví dụ như `<Resource>`, `<Resources>`, `<Entity>`, `<Service>`, `<Request>`, `<Response>`, `<MessageHelper>` là placeholder. Khi implement phải thay bằng tên thật của module/feature trong repo hiện tại.

---

## 1. Portability Rules

File này dùng được cho nhiều dự án, nhưng vẫn giữ một khuôn thiết kế API/controller nhất quán.

- Không hard-code tên domain cụ thể như `User`, `Brand`, `Product`, `Customer`, `Voucher`.
- Không hard-code service cụ thể như `IUserService`, `IBrandService`.
- Không hard-code permission constant cụ thể như `MxmResource`, `MxmAction`, `JwtScheme`.
- Không hard-code message helper cụ thể như `Messages<T>` nếu project hiện tại không dùng.
- Không hard-code path như `src/Web/Controllers/BaseController.cs` nếu repo hiện tại dùng path khác.
- Không hard-code response wrapper cụ thể nếu project hiện tại có wrapper khác.
- Không hard-code validator/mapping framework cụ thể nếu project hiện tại có pattern khác.
- Nếu project hiện tại có `BaseController`, response wrapper, permission attribute, message helper, hoặc current user service riêng thì dùng đúng pattern đó.
- Nếu project không có pattern tương ứng, dùng pattern API/controller đang tồn tại nhiều nhất trong repo.
- Nếu không chắc, inspect controller/API handler tương tự gần nhất trước khi tạo mới.
- Phần duy nhất được ghi tên hard-code của từng project là `Project Binding Section`.

---

## 2. Nguyên tắc cốt lõi

- Controller/API handler chỉ điều phối request.
- Controller không chứa business logic.
- Controller không query database trực tiếp.
- Controller không inject repository/ORM context nếu project quy định data access thuộc service/use case layer.
- Controller không tự xử lý lỗi nghiệp vụ bằng response thủ công nếu project dùng exception/result middleware.
- Controller không tự lấy user context nếu project quy định service/use case xử lý current user.
- Controller action nên forward `CancellationToken` hoặc request context nếu project có convention này.
- Endpoint cần auth phải dùng authorization pattern hiện có của project.
- Response phải theo wrapper/result/raw-response convention hiện có của project.
- Request validation phải theo convention hiện có của project.

---

## 3. Base Controller / API Base Pattern

Nếu project có base controller, tất cả controller nên kế thừa base controller đó.

// <path/to/BaseController.cs>
[Route("<base-route-pattern>")]
[ApiController]
public abstract class <BaseController> : ControllerBase
{
// Response helper methods nếu project có
}

Ví dụ pattern thường gặp:

[Route("api/[controller]")]
[ApiController]
public abstract class <BaseController> : ControllerBase
{
protected ActionResult<SuccessWrapper<TData>> <OkHelper><TData>(
TData? data = default,
string? message = default);

    protected ActionResult<SuccessWrapper<TData>> <CreatedHelper><TData>(
        string uri,
        TData? data = default,
        string? message = default);

    protected ActionResult<SuccessWrapper<TData>> <AcceptedHelper><TData>(
        TData? data = default,
        string? message = default);

}

Nếu project không có base controller:

- Dùng controller/route handler pattern đang tồn tại.
- Không tự tạo base controller mới nếu scope feature không yêu cầu.
- Response format vẫn phải theo convention hiện có.
- Nếu cần tạo base controller mới, việc đó phải được ghi rõ trong plan và có lý do kiến trúc.

---

## 4. Quy tắc đặt tên controller / route handler

### Controller class

Pattern đề xuất:

<Resources>Controller

Trong đó:

- `<Resources>` là tên resource dạng số nhiều nếu project đang dùng REST-style plural resource.
- Tên controller dùng PascalCase nếu project dùng C#/.NET hoặc convention tương đương.
- Không đặt tên controller theo action đơn lẻ nếu controller đại diện cho resource.
- Nếu project dùng feature/vertical slice route handler thay controller, đặt tên theo convention hiện có.

Ví dụ placeholder:

<Resources>Controller
<FeatureResources>Controller
<AdminResources>Controller

### Route resource

Pattern đề xuất:

api/<resources>

Hoặc nếu project dùng route prefix qua `[controller]`:

api/[controller]

Rule:

- Route phải theo convention hiện có của project.
- Resource route nên dùng plural nếu project đang dùng plural.
- Không tự đổi naming style của route trong một module đã có convention.
- Nested route chỉ dùng khi thể hiện quan hệ sở hữu hoặc action con rõ ràng.

Ví dụ:

GET api/<resources>
GET api/<resources>/{id}
POST api/<resources>
PUT api/<resources>/{id}
POST api/<resources>/{id}/<action>
GET api/<resources>/{id}/<child-resources>

---

## 5. Tổ chức controller lớn

> Nội dung chi tiết nằm ở `references/appendix.md` (mục «5. Tổ chức controller lớn»). Đọc file đó khi cần.

## 6. Inject dependency qua constructor

> Nội dung chi tiết nằm ở `references/appendix.md` (mục «6. Inject dependency qua constructor»). Đọc file đó khi cần.

## 7. Method Naming & HTTP Verb Mapping

Tên method nên mô tả hành động nghiệp vụ/API, không mô tả công nghệ triển khai.

| Method name pattern                    | HTTP verb                                      | Route pattern                         | Mục đích                                  |
| -------------------------------------- | ---------------------------------------------- | ------------------------------------- | ----------------------------------------- |
| `CreateAsync`                          | `[HttpPost]`                                   | `api/<resources>`                     | Tạo mới resource                          |
| `UpdateAsync`                          | `[HttpPut("{id:<constraint>}")]`               | `api/<resources>/{id}`                | Cập nhật resource                         |
| `GetAsync`                             | `[HttpGet("{id:<constraint>}")]`               | `api/<resources>/{id}`                | Lấy chi tiết một resource                 |
| `SearchAsync`                          | `[HttpGet]`                                    | `api/<resources>`                     | Danh sách chính có filter/sort/pagination |
| `Search<Subject>Async`                 | `[HttpGet("{id:<constraint>}/<subjects>")]`    | `api/<resources>/{id}/<subjects>`     | Danh sách con hoặc list phụ               |
| `DeleteAsync`                          | `[HttpDelete("{id:<constraint>}")]`            | `api/<resources>/{id}`                | Xóa một resource nếu project dùng DELETE  |
| `DeleteRangeAsync` / `BulkDeleteAsync` | `[HttpPost("<bulk-delete-route>")]`            | `api/<resources>/<bulk-delete-route>` | Xóa nhiều nếu project dùng bulk action    |
| `<ActionName>Async`                    | `[HttpPost("<ActionName>")]` hoặc verb phù hợp | `api/<resources>/<action>`            | Custom action                             |

### Quy tắc đặt tên list endpoint

- Dùng `SearchAsync` khi đây là danh sách chính duy nhất của controller.
- Dùng `Search<Subject>Async` khi có nhiều list trong cùng controller/service.
- Tên `<Subject>` nên là đối tượng nghiệp vụ trả về, không phải công nghệ triển khai.
- Tránh tên như `GetListAsync`, `GetAllAsync`, `SearchByDbAsync`, `SearchElasticAsync`, trừ khi repo hiện tại đã quy định rõ khác.
- Không dùng tên method chứa response type, ví dụ `GetResourceResponseAsync`, nếu project không có convention đó.

Ví dụ placeholder:

[HttpGet("{id:guid}/<ChildResources>")]
public async Task<ActionResult<WrappedPaginationResponse>> Search<ChildResources>Async(
[FromRoute] Guid id,
[FromQuery] <SearchChildResourcesRequest> request,
CancellationToken cancellationToken)
{
return <OkHelper>(
await resourceService.Search<ChildResources>Async(id, request, cancellationToken),
<MessageHelper>.<SearchMessage>());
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

## 9. Validation

> Nội dung chi tiết nằm ở `references/appendix.md` (mục «9. Validation»). Đọc file đó khi cần.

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

## 11. Idempotency và Retry-sensitive Endpoints

> Nội dung chi tiết nằm ở `references/appendix.md` (mục «11. Idempotency và Retry-sensitive Endpoints»). Đọc file đó khi cần.

## 12. Concurrency qua HTTP Contract

> Nội dung chi tiết nằm ở `references/appendix.md` (mục «12. Concurrency qua HTTP Contract»). Đọc file đó khi cần.

## 13. Correlation / Trace Context

> Nội dung chi tiết nằm ở `references/appendix.md` (mục «13. Correlation / Trace Context»). Đọc file đó khi cần.

## 14. CRUD Action Examples

> Nội dung chi tiết nằm ở `references/appendix.md` (mục «14. CRUD Action Examples»). Đọc file đó khi cần.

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

## 17. Authorization

Endpoint cần authentication/authorization phải dùng authorization pattern của project.

Pattern placeholder với permission attribute:

[<AuthorizationAttribute>(
schemes: new[] { <AuthScheme> },
permissions: <ResourcePermission> + <ActionPermission>)]

Pattern placeholder với policy:

[Authorize(Policy = "<PolicyName>")]

Pattern placeholder với role:

[Authorize(Roles = "<RoleName>")]

Rule:

- Endpoint public là ngoại lệ, phải có lý do rõ.
- Endpoint liên quan dữ liệu user hiện tại phải giới hạn theo current user ở service/use case.
- Không cho client truyền `userId/customerId/tenantId` nhạy cảm nếu giá trị đó phải lấy từ token/context.
- Không bỏ qua permission cho endpoint mới nếu endpoint tương tự có permission.
- Permission resource/action phải theo naming convention hiện có.
- Nếu endpoint dành cho admin/operator, data scope phải rõ.
- Nếu endpoint dành cho current user, route và service method phải tránh thao tác thay user khác trừ khi requirement cho phép.

---

## 18. Current User / Context

> Nội dung chi tiết nằm ở `references/appendix.md` (mục «18. Current User / Context»). Đọc file đó khi cần.

## 19. XML Doc / API Comments

> Nội dung chi tiết nằm ở `references/appendix.md` (mục «19. XML Doc / API Comments»). Đọc file đó khi cần.

## 20. Full Generic Example

> Nội dung chi tiết nằm ở `references/appendix.md` (mục «20. Full Generic Example»). Đọc file đó khi cần.

## 17. Project Binding Section

Khi đưa template này vào một dự án cụ thể, team nên fill phần dưới đây một lần.

| Concern                    | Project value                                            |
| -------------------------- | -------------------------------------------------------- |
| Base controller            | `<BaseController name or N/A>`                           |
| Controller root path       | `<path or N/A>`                                          |
| Base route pattern         | `<api/[controller] or project route pattern>`            |
| Success wrapper            | `<Success wrapper type or N/A>`                          |
| Error wrapper              | `<Error wrapper type or N/A>`                            |
| OK helper                  | `<Ok helper method or N/A>`                              |
| Created helper             | `<Created helper method or N/A>`                         |
| Accepted helper            | `<Accepted helper method or N/A>`                        |
| No-content pattern         | `<NoContent/helper/wrapper/N/A>`                         |
| Message helper             | `<Messages<T> / localizer / raw message / N/A>`          |
| Message key format         | `<Mes.Resource.Action.Successfully / project pattern>`    |
| Authorization attribute    | `<HasPermission / Authorize / custom guard / N/A>`       |
| Auth schemes               | `<scheme constants or N/A>`                              |
| Permission constants       | `<resource/action constants or N/A>`                     |
| Query request base         | `<QueryContainer / PageRequest / N/A>`                   |
| Pagination response        | `<PaginationResponse<T> / Page<T> / N/A>`                |
| Current user abstraction   | `<ICurrentUser / UserContext / ClaimsPrincipal / N/A>`   |
| Validation pattern         | `<FluentValidation / DataAnnotations / Schema / Manual>` |
| Error handling pattern     | `<Typed exception / Result pattern / framework-native>`  |
| XML/API docs language      | `<Vietnamese / English / N/A>`                           |
| Partial controller allowed | `<Yes / No / Existing only>`                             |

Ví dụ khi áp dụng vào project cụ thể:

| Base controller | `BaseController` |
| Success wrapper | `SuccessResultWrapper<T>` |
| OK helper | `OkWrapper` |
| Created helper | `CreatedWrapper` |
| Message helper | `Messages<T>` |
| Message key format | `Mes.<Resource>.<Action>.<Successfully/Failed>` |
| Authorization attribute | `HasPermission` |
| Query request base | `QueryContainer` |
| Pagination response | `PaginationResponse<T>` |

> Bảng trên là nơi duy nhất nên ghi tên hard-code của từng project. Phần guideline bên trên giữ generic để tái sử dụng.

---

## 18. Checklist khi tạo/sửa API

Trước khi hoàn tất API/controller mới, kiểm tra:

- [ ] Controller/API handler không chứa business logic phức tạp.
- [ ] Controller/API handler không query database trực tiếp nếu project cấm.
- [ ] Controller gọi đúng service/use case/application handler.
- [ ] Method name đúng convention.
- [ ] HTTP verb và route đúng mục đích.
- [ ] Request binding đúng nguồn dữ liệu.
- [ ] Request/input được validate theo convention project.
- [ ] Response dùng wrapper/result/raw-response đúng convention.
- [ ] Success/error message dùng message provider đúng resource/action, không hard-code string.
- [ ] Error handling đúng convention project.
- [ ] Endpoint protected có authorization.
- [ ] Current user/data scope không lấy từ input không đáng tin.
- [ ] `CancellationToken` hoặc request context được forward nếu project yêu cầu.
- [ ] XML doc/API comment đầy đủ nếu project yêu cầu.
- [ ] Không hard-code tên/pattern của dự án khác.
- [ ] Không tạo route/action trùng hoặc phá API contract hiện có.

---

## 19. Things to Avoid

| Rule                                                                                 | Why                                      |
| ------------------------------------------------------------------------------------ | ---------------------------------------- |
| Không đặt business logic trong controller                                            | Controller chỉ điều phối request         |
| Không inject repository/ORM context trực tiếp vào controller nếu project cấm         | Data access thuộc service/use case layer |
| Không đặt tên list method theo công nghệ triển khai                                  | Tên method nên mô tả nghiệp vụ           |
| Không tạo response format mới                                                        | Giữ API contract thống nhất              |
| Không bỏ authorization trên endpoint protected                                       | Tránh lộ dữ liệu hoặc bypass quyền       |
| Không lấy current user từ body/query nếu phải lấy từ token/context                   | Tránh giả mạo user                       |
| Không bỏ `CancellationToken`/request context nếu project yêu cầu                     | Hỗ trợ cancellation và consistency       |
| Không tạo request mới mà thiếu validation nếu project yêu cầu                        | Đảm bảo input hợp lệ                     |
| Không dùng domain ví dụ cũ làm tên thật trong project mới                            | Tránh hard-code sai context              |
| Không áp permission/message/wrapper của project khác                                 | Mỗi project có convention riêng          |
| Không tự tạo base controller/wrapper/permission system mới nếu project đã có pattern | Tránh phá architecture hiện có           |
| Không return lỗi thủ công nếu project đã có middleware/result pattern                | Giữ error response nhất quán             |

---

## Done when:
- Controller được thiết kế mỏng (Thin Controller), route nhất quán RESTful, bảo vệ bằng Authorization, bọc response theo convention và forward `CancellationToken`.

## Next step:
- Kiểm tra tính tương thích của API qua Unit Test (`code-unit-test`) và cập nhật tài liệu New Flow (`flow-new-flow-output`).
