---
name: code-validations
description: "Cẩm nang kiểm thực dữ liệu (Validation) đa tầng: phân định FluentValidation và Domain Rule, xử lý async validation, chống race condition và bọc lỗi chuẩn mực."
---

# Multi-Tier Validation Playbook

Skill này cung cấp kiến trúc kiểm thực dữ liệu toàn diện trong .NET/C#. Mục tiêu cốt lõi: **Ngăn chặn dữ liệu rác từ cửa ngõ API, bảo vệ tính toàn vẹn nghiệp vụ và xử lý triệt để bài toán tranh chấp dữ liệu (Race Condition).**

---

## 1. Kiến Trúc Phòng Thủ 3 Tầng (3-Tier Defense)

Validation không phải là một file đơn lẻ mà là một hệ thống phòng thủ 3 tầng rõ rệt:

```text
┌────────────────────────────────────────────────────────┐
│ Tầng 1: Input / Contract Validation (FluentValidation) │
│ - Kiểm tra định dạng: NotEmpty, Length, Email, Range   │
│ - Fail-fast ngay tại cửa ngõ Controller / Pipeline     │
└──────────────────────────┬─────────────────────────────┘
                           │
┌──────────────────────────▼─────────────────────────────┐
│ Tầng 2: Business & Domain Validation (Service / Domain)│
│ - Trạng thái nghiệp vụ: Đơn hàng đã hủy không được sửa │
│ - Quyền hạn & Phân quyền dữ liệu (Multi-tenant scope)  │
└──────────────────────────┬─────────────────────────────┘
                           │
┌──────────────────────────▼─────────────────────────────┐
│ Tầng 3: Persistence Guard (Database Constraints)       │
│ - Unique Index, Foreign Key, Check Constraint          │
│ - Chặn đứng race condition khi nhiều request cùng gửi  │
└────────────────────────────────────────────────────────┘
```

---

## 2. Kỹ Thuật FluentValidation Nâng Cao

### 2.1. Cấu hình Fail-Fast với `CascadeMode.Stop`
Ngăn việc kiểm tra các rule tốn kém nếu rule cơ bản trước đó đã thất bại:

```csharp
public sealed class RegisterUserCommandValidator : AbstractValidator<RegisterUserCommand>
{
    public RegisterUserCommandValidator()
    {
        // Khi 1 rule thất bại trên 1 thuộc tính, dừng ngay không check tiếp thuộc tính đó
        ClassLevelCascadeMode = CascadeMode.Stop;

        RuleFor(x => x.Email)
            .NotEmpty().WithMessage("Email không được để trống.")
            .EmailAddress().WithMessage("Email không đúng định dạng.")
            .MaximumLength(150).WithMessage("Email tối đa 150 ký tự.");

        RuleFor(x => x.Password)
            .NotEmpty().WithMessage("Mật khẩu không được để trống.")
            .MinimumLength(8).WithMessage("Mật khẩu tối thiểu 8 ký tự.")
            .Matches(@"[A-Z]").WithMessage("Mật khẩu phải chứa ít nhất 1 chữ hoa.")
            .Matches(@"[0-9]").WithMessage("Mật khẩu phải chứa ít nhất 1 chữ số.");
    }
}
```

---

### 2.2. Kiểm Tra Async Với Cơ Sở Dữ Liệu (`MustAsync`) & CancellationToken
Dùng để kiểm tra nhanh sự tồn tại của dữ liệu khóa ngoại (Foreign Key Lookup):

```csharp
public sealed class CreateOrderCommandValidator : AbstractValidator<CreateOrderCommand>
{
    public CreateOrderCommandValidator(ICustomerRepository customerRepo)
    {
        RuleFor(x => x.CustomerId)
            .NotEmpty()
            .MustAsync(async (customerId, cancellationToken) =>
            {
                return await customerRepo.ExistsAsync(customerId, cancellationToken);
            })
            .WithMessage("Khách hàng không tồn tại trong hệ thống.");

        // Kiểm tra từng phần tử trong danh sách con
        RuleForEach(x => x.Items).ChildRules(items =>
        {
            items.RuleFor(i => i.Quantity).GreaterThan(0).WithMessage("Số lượng phải lớn hơn 0.");
            items.RuleFor(i => i.UnitPrice).GreaterThan(0).WithMessage("Đơn giá phải lớn hơn 0.");
        });
    }
}
```

---

### 2.3. Rule Phụ Thuộc Điều Kiện (`When` / `Unless`)
```csharp
RuleFor(x => x.TaxNumber)
    .NotEmpty()
    .WithMessage("Mã số thuế là bắt buộc đối với khách hàng doanh nghiệp.")
    .When(x => x.CustomerType == CustomerType.Corporate);
```

---

### 2.4. Xác Thực Magic Bytes Cho Tệp Tải Lên (`IFormFile`)

Không chỉ dựa vào đuôi file hoặc MIME type. Bắt buộc kiểm tra 12 bytes đầu tiên:

```csharp
public static class FileValidationExtensions
{
    public static IRuleBuilderOptions<T, IFormFile?> IsValidFile<T>(
        this IRuleBuilder<T, IFormFile?> ruleBuilder, FileCategory category)
        => ruleBuilder.Must(file =>
        {
            if (file is null) return true;
            byte[] header = new byte[12];
            using var stream = file.OpenReadStream();
            int read = stream.Read(header, 0, header.Length);
            return read > 0 && MatchesMagicBytes(header[..read], category);
        });
}
```

---

## 3. Tử Huyệt Race Condition & Giải Pháp Xử Lý

### Cảnh báo hiểu lầm tai hại:
Nhiều lập trình viên nghĩ rằng viết `MustAsync(async email => !await _repo.AnyAsync(email))` trong Validator là đã xong bài toán Uniqueness.
**Thực tế**: Nếu 2 request đăng ký cùng 1 email gửi tới cách nhau 5 mili-giây, cả 2 cùng vượt qua bước `MustAsync` và cùng chèn vào DB $\rightarrow$ Bị trùng lặp dữ liệu nghiêm trọng!

### Quy tắc xử lý chuẩn mực:
1. `MustAsync` trong Validator chỉ đóng vai trò **Pre-check thân thiện** (User-friendly message).
2. **Lớp chặn sống còn**: Bắt buộc phải có **Unique Index** ở mức Database schema:
   `CREATE UNIQUE INDEX ix_users_email ON users(email);`
3. **Bắt ngoại lệ tại Service/Repository**:
   Khi DB ném lỗi vi phạm Unique Constraint, bắt lỗi và ánh xạ sang lỗi nghiệp vụ chuẩn:

```csharp
try
{
    await _userRepo.AddAsync(user, cancellationToken);
    await _unitOfWork.SaveChangesAsync(cancellationToken);
}
catch (DbUpdateException ex) when (IsUniqueConstraintViolation(ex))
{
    // Ánh xạ lỗi DB thành Business Conflict Exception
    throw new ConflictException("Email này đã được đăng ký bởi tài khoản khác.");
}
```

---

## 4. Tự Động Hóa Validation Qua MediatR Pipeline Behavior

Thay vì gọi `validator.ValidateAsync(...)` thủ công trong từng Controller Action, tự động hóa bằng MediatR Pipeline:

```csharp
public sealed class ValidationBehavior<TRequest, TResponse>(
    IEnumerable<IValidator<TRequest>> validators)
    : IPipelineBehavior<TRequest, TResponse>
    where TRequest : notnull
{
    public async Task<TResponse> Handle(
        TRequest request,
        RequestHandlerDelegate<TResponse> next,
        CancellationToken cancellationToken)
    {
        if (!validators.Any())
        {
            return await next();
        }

        var context = new ValidationContext<TRequest>(request);
        var validationResults = await Task.WhenAll(
            validators.Select(v => v.ValidateAsync(context, cancellationToken)));

        var failures = validationResults
            .SelectMany(r => r.Errors)
            .Where(f => f is not null)
            .ToList();

        if (failures.Count != 0)
        {
            throw new CustomValidationException(failures);
        }

        return await next();
    }
}
```

---

## 5. Checklist Tự Kiểm Tra Validation

- [ ] Validator có bị nhét logic nghiệp vụ phức tạp của Service vào không?
- [ ] Các rule `MustAsync` có truyền `CancellationToken` xuống Database không?
- [ ] Các trường dữ liệu mang tính Unique có được bảo vệ bằng Unique Index trong Database không?
- [ ] Mã lỗi và thông báo lỗi có tuân thủ đúng chuẩn chung của dự án (`Messages<T>`) không?
- [ ] Các collection có được kiểm tra bằng `RuleForEach` thay vì bỏ qua không?

## Done when:
- Các lớp kiểm thực dữ liệu được phân chia rành mạch giữa Input, Business và Database Constraint.

## Next step:
- Kiểm thử các ca biên bằng `TestValidate` trong Unit Test (`code-unit-test`) hoặc chuyển sang phase triển khai.
