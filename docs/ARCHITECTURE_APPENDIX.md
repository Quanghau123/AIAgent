# Phụ lục Architecture Rules (SOLID, Best Practices, Mediator)

> Phụ lục tách ra từ `rules/architecture.md` để phần bắt buộc nằm gọn trong giới hạn 24.000 byte mà Antigravity nạp. Nội dung giữ nguyên, không rút gọn.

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
