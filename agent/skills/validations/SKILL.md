name: validations
description: Pattern validation cho backend .NET: input validation, business validation, async lookup validation, uniqueness, race conditions, validator placement, và khi nào rule nên ở validator vs service vs DB constraint. Load khi tạo request validator, domain guard, hoặc review validation flow.

# Validation Pattern

> Khi validator có `.WithMessage(...)` hoặc trả validation/business error, đọc thêm `agent/skills/message-convention/SKILL.md` trước khi code. Không hard-code message string nếu project có `Messages<T>`/message provider.

## Nguyên tắc cốt lõi

- Validation không phải một lớp duy nhất.
- Tách rõ input validation, business validation, và persistence-level protection.
- Không phải mọi rule đều nên nhét vào validator class.

---

## Các lớp validation

### Input / shape validation

Phù hợp ở request validator:

- required field
- length/range/format
- enum parse
- basic collection rules

### Business validation

Phù hợp ở service/use-case/domain:

- trạng thái nghiệp vụ
- permission/data scope
- rule dựa trên nhiều entity hoặc external state
- decision phụ thuộc current user/time/context

### Persistence protection

Phù hợp ở DB/schema:

- unique constraint
- FK constraint
- not null
- concurrency token

---

## Validator vs Service

Không có ranh giới tuyệt đối, nhưng guideline an toàn là:

- validator xử lý input contract và các rule đơn giản, deterministic
- service xử lý rule cần database/external lookup hoặc có race risk

Có thể dùng async validator cho lookup nhẹ nếu project chấp nhận pattern đó, nhưng:

- không xem async validator là backstop duy nhất cho uniqueness
- vẫn cần DB constraint cho rule có race condition

---

## Uniqueness & Race Condition

Check “đã tồn tại chưa” trong validator/service chỉ là pre-check thân thiện.

Nó không thay thế:

- unique index
- conflict handling khi 2 request cùng qua pre-check

Rules:

- Nếu rule là uniqueness thật sự, DB vẫn phải bảo vệ.
- Validation layer nên chuẩn bị message lỗi tốt, còn persistence layer là lớp chặn cuối.

---

## Error Message & Contract

- Message nên nhất quán theo project convention
- Không hard-code text lung tung trong nhiều validator/service
- Nếu project dùng message provider/localization, bám đúng pattern đó
- Nếu project dùng `Messages<T>`, `.WithMessage(...)` phải dùng đúng entity/resource sở hữu message, ví dụ `Messages<Product>.Required(x => x.Name)`; không dùng raw text hoặc request type nếu convention dùng entity.

---

## Composition & Reuse

- Reuse validator/base rule khi contract chia sẻ nhiều field
- Không trừu tượng hóa quá sớm nếu chỉ có 1 use case
- Cross-field rule có thể nằm trong validator nếu vẫn là input semantics

---

## Performance & Side Effects

- Tránh gọi nhiều DB query trong validator cho list lớn
- Tránh external API call trong validator nếu có thể defer vào service flow
- Validator nên nhẹ và dễ đoán

---

## Nếu project dùng stack cụ thể

### Nếu dùng FluentValidation

- Đây là lựa chọn tốt cho request/input validation.
- Có thể dùng `CascadeMode.Stop` để fail fast.
- Có thể compose validator bằng `Include(...)` hoặc validator con khi contract chia sẻ rule.

### Nếu project có middleware/filter map validation error

- Controller không nên tự dựng validation response riêng từng nơi.

### Nếu project có message provider/localization

- Validator và service nên dùng cùng convention message đó.
- Đọc `message-convention` để chọn đúng provider/action/property overload trước khi thêm message mới.

---

## Mẫu code

### Mẫu request validator

```csharp
public sealed class CreateProductRequestValidator : AbstractValidator<CreateProductRequest>
{
    public CreateProductRequestValidator()
    {
        RuleFor(x => x.Name)
            .NotEmpty()
            .WithMessage(Messages<Product>.Required(x => x.Name))
            .MaximumLength(200)
            .WithMessage(Messages<Product>.OverLength(x => x.Name));

        RuleFor(x => x.Price)
            .GreaterThanOrEqualTo(0)
            .WithMessage(Messages<Product>.Invalid(x => x.Price));
    }
}
```

### Mẫu business validation trong service

```csharp
bool categoryExists = await repositoryWrapper.Repository<Category>()
    .AnyAsync(x => x.Id == request.CategoryId, cancellationToken);

if (!categoryExists)
{
    throw new BadRequestException(Messages<Category>.NotFound());
}
```

### Mẫu uniqueness: pre-check + DB protection

```csharp
bool exists = await repositoryWrapper.Repository<Product>()
    .AnyAsync(x => x.Code == request.Code, cancellationToken);

if (exists)
{
    throw new ConflictException(Messages<Product>.AlreadyExist(x => x.Code));
}

// DB unique index vẫn là lớp chặn cuối
```

---

## Things to Avoid

| Rule | Why |
| --- | --- |
| Nhét toàn bộ business rule vào validator | Validator quá nặng và khó maintain |
| Dùng validator pre-check thay DB unique constraint | Không chống được race |
| Gọi external API đắt đỏ trong validator mặc định | Chậm request và khó kiểm soát |
| Hard-code error text khắp nơi | Khó nhất quán/localize |
| Dùng request DTO làm `Messages<T>` khi project convention dùng entity/resource | Message key sai resource |
| Bỏ qua validation ở service vì “validator đã check rồi” | Thiếu lớp bảo vệ nghiệp vụ |
