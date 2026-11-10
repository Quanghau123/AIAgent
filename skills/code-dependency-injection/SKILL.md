---
name: code-dependency-injection
description: "Guide dependency injection, service registration, lifetimes, scanning, decorators, and boundaries."
---

# Dependency Injection / Service Registration Pattern

> Nếu repo có `Infrastructure/Facades/*/Startup.cs`, marker interface hoặc scanning convention, đọc thêm `skills/ops-facade-reuse/SKILL.md` trước khi đăng ký service để dùng đúng composition root/lifetime hiện có.

## Project Binding Section

> Section này bind convention riêng của từng project.
> Khi áp dụng sang project khác, chỉ thay phần binding này, không sửa core pattern.

| Placeholder | Project-specific value |
|---|---|
| `<CompositionRoot>` | File/module đăng ký service, ví dụ: `Program.cs`, `Startup.cs`, `DependencyInjection.cs` |
| `<ServiceMarkerInterfaces>` | Marker interfaces nếu project dùng, ví dụ: `IScopedService`, `ITransientService`, `ISingletonService` |
| `<ScanningLibrary>` | Thư viện scanning nếu có, ví dụ: `Scrutor` |
| `<ModuleRoot>` | Root module/service folder |
| `<ServiceInterface>` | Interface service |
| `<ServiceImplementation>` | Class implement service |
| `<CurrentUserAbstraction>` | Abstraction current user/context nếu có |
| `<ClockAbstraction>` | Abstraction thời gian nếu có |
| `<UnitOfWorkAbstraction>` | Repository/UoW abstraction nếu có |
| `<ExternalClientAbstraction>` | Abstraction cho external client/gateway nếu có |
| `<ConfigurationOptions>` | Options class pattern nếu có |

---

## Nguyên tắc cốt lõi

- DI chỉ nên được cấu hình ở composition root.
- Business logic phụ thuộc abstraction, không phụ thuộc concrete infrastructure implementation.
- Ưu tiên constructor injection.
- Không dùng service locator pattern trong runtime business code.
- Lifetime phải được chọn theo behavior thực tế của dependency, không chọn theo thói quen.
- Nếu project đã có pattern marker interface hoặc scanning, dùng đúng pattern đó.
- Nếu project chưa có scanning, đăng ký explicit vẫn là lựa chọn tốt và dễ trace hơn.

---

## Composition Root

Mọi đăng ký service nên đi qua `<CompositionRoot>`.

Ví dụ generic:

```csharp
public static class DependencyInjection
{
    public static IServiceCollection AddApplicationServices(this IServiceCollection services)
    {
        services.AddScoped<IOrderService, OrderService>();
        services.AddScoped<IInvoiceService, InvoiceService>();

        return services;
    }
}
```

Rules:

- Không rải `AddScoped/AddTransient/AddSingleton` khắp codebase nếu project có module registration tập trung.
- Không đăng ký service trong controller, middleware runtime path, hoặc business method.
- Nếu project theo module, mỗi module có thể có extension registration riêng, nhưng vẫn phải được gọi từ composition root.

---

## Constructor Injection

Đây là default pattern.

```csharp
public class <ServiceImplementation> : <ServiceInterface>
{
    private readonly <UnitOfWorkAbstraction> unitOfWork;
    private readonly ILogger<<ServiceImplementation>> logger;

    public <ServiceImplementation>(
        <UnitOfWorkAbstraction> unitOfWork,
        ILogger<<ServiceImplementation>> logger)
    {
        this.unitOfWork = unitOfWork;
        this.logger = logger;
    }
}
```

Rules:

- Constructor chỉ nhận dependency thật sự cần cho class đó.
- Nếu constructor quá dài, xem lại class có đang ôm quá nhiều responsibility không.
- Không inject service chỉ để gọi 1 helper rất nhỏ nếu helper đó nên là private method hoặc pure function.

---

## Lifetime Selection

Không có một lifetime đúng cho mọi service. Chọn theo behavior:

### `Scoped`

Dùng khi dependency gắn với request/operation scope hoặc phụ thuộc scoped dependency như DbContext/UoW.

Phù hợp:

- application service
- use-case handler
- repository wrapper
- service dùng DbContext

### `Transient`

Dùng khi object nhẹ, stateless, không giữ expensive state, và không cần chia sẻ trong cùng scope.

Phù hợp:

- pure mapper/helper stateless
- policy object nhẹ
- formatter/builder không giữ state

### `Singleton`

Dùng khi object stateless hoặc thread-safe, có thể dùng chung toàn app, và không phụ thuộc scoped service.

Phù hợp:

- cache abstraction wrapper nội bộ nếu implementation thread-safe
- clock/config provider đặc biệt
- registry/metadata provider

Rules:

- Không inject scoped service vào singleton.
- Singleton không được giữ mutable state không thread-safe.
- Nếu chưa chắc giữa scoped và transient cho business service có DbContext/UoW phía dưới, chọn scoped an toàn hơn.
- Nếu service cần per-request cache nội bộ, scoped thường hợp lý hơn singleton.

---

## Registration Styles

Không ép mọi project dùng một kiểu duy nhất.

### Explicit registration

Phù hợp khi:

- project vừa và nhỏ
- muốn trace rất rõ service nào được đăng ký
- team ưu tiên explicit hơn magic

```csharp
services.AddScoped<IOrderService, OrderService>();
services.AddScoped<IPaymentPolicy, PaymentPolicy>();
```

### Scanning / convention-based registration

Phù hợp khi:

- codebase lớn
- naming hoặc marker interface nhất quán
- team chấp nhận thêm một lớp convention để giảm boilerplate

Ví dụ với marker interface:

```csharp
services.Scan(scan => scan
    .FromAssembliesOf(typeof(IScopedService))
    .AddClasses(classes => classes.AssignableTo<IScopedService>())
    .AsImplementedInterfaces()
    .WithScopedLifetime());
```

Rules:

- Scanning chỉ nên dùng khi convention thật sự ổn định.
- Nếu scanning làm khó trace runtime wiring, ưu tiên explicit registration ở module quan trọng.
- Marker interface là công cụ tiện lợi, không phải bắt buộc cho mọi repo.

---

## Open Generic Registration

Dùng khi abstraction generic lặp lại đúng cùng pattern implementation.

```csharp
services.AddScoped(typeof(IRepository<>), typeof(EfRepository<>));
```

Phù hợp khi:

- repository generic
- validator pipeline generic
- strategy generic thật sự đồng nhất

Không phù hợp khi:

- mỗi type có behavior khác nhau đáng kể
- generic registration làm che mờ business-specific wiring

---

## Decorator Pattern

Decorator hữu ích khi cần thêm behavior ngang mà không sửa service gốc.

Phù hợp:

- logging
- caching
- retry/policy
- audit
- authorization pre-check đặc thù

Không phải lúc nào cũng nên dùng:

- Nếu chỉ có một nơi cần logic thêm, private method hoặc wrapper cụ thể có thể rõ hơn.
- Nếu decorator chain quá dài, trace flow sẽ khó.

---

## Options / Configuration Injection

Ưu tiên bind config vào options class thay vì rải string key.

```csharp
services.Configure<<ConfigurationOptions>>(
    configuration.GetSection("<SectionName>"));
```

Rules:

- Không inject `IConfiguration` sâu vào business service nếu chỉ cần vài config field ổn định.
- Với value thay đổi theo runtime reload, cân nhắc `IOptionsMonitor`.
- Với config đọc trong scope request nhưng không cần reload, `IOptionsSnapshot` có thể phù hợp.
- Với config ổn định toàn app, `IOptions` thường đủ.

---

## Allowed Dependencies in Services

Business service thường được inject:

- `<UnitOfWorkAbstraction>`
- `ILogger<T>`
- `<CurrentUserAbstraction>`
- `<ClockAbstraction>`
- `<ExternalClientAbstraction>`
- validator/factory/policy abstraction

Tránh:

- `IServiceProvider` trong business service
- concrete DbContext nếu project đã chuẩn hóa qua UoW/repository
- concrete external SDK client nếu đã có gateway abstraction

---

## Service Locator: Khi nào tránh, khi nào chấp nhận

Mặc định: tránh.

Không dùng trong business flow:

```csharp
public async Task HandleAsync()
{
    var service = serviceProvider.GetRequiredService<IOrderService>();
    await service.ProcessAsync();
}
```

Có thể chấp nhận trong một số hạ tầng:

- middleware / filter / factory / plugin loader
- integration point cần resolve service theo runtime type
- background framework callback bị framework control lifecycle

Ngay cả khi chấp nhận:

- chỉ dùng ở outer infrastructure boundary
- không để lan vào business logic chính

---

## Scope Management

Thông thường HTTP request đã có scope sẵn.

Chỉ tự tạo scope khi thực sự cần ở outer infrastructure boundary:

- background service
- hosted service
- queue consumer loop
- startup seeding tool

Rules:

- Không tự tạo scope trong service method bình thường.
- Không resolve scoped service từ root provider rồi giữ lâu dài.
- Với background loop, mỗi message/job nên có scope riêng nếu flow dùng scoped dependency.

---

## Background Processing

Khi xử lý background job/message:

- tạo scope theo mỗi unit of work xử lý
- resolve scoped service bên trong scope
- dispose scope đúng vòng đời

Pattern này phù hợp khi mỗi message là một transaction/business operation riêng. Nếu framework đã tạo scope giúp bạn, dùng scope của framework thay vì tạo thêm.

---

## Anti-patterns

- Inject quá nhiều dependency vào một service rồi dùng như god service.
- Đăng ký cùng abstraction với nhiều implementation nhưng không có strategy/keyed resolution rõ ràng.
- Singleton giữ state mutable theo user/request.
- Dùng DI để giấu coupling thay vì giải coupling thật.
- Resolve service động bằng string/type lookup trong business logic thường ngày.
- `new` concrete dependency trực tiếp trong service thay vì để DI quản lý.

---

## Decision Guide

### Khi nào explicit registration hợp lý hơn scanning?

- Module quan trọng, cần dễ trace
- Team nhỏ, ít boilerplate
- Số registration không quá lớn

### Khi nào scanning hợp lý hơn explicit?

- Nhiều service lặp pattern giống nhau
- Marker interface/convention đã ổn định
- Team chấp nhận tradeoff traceability để giảm boilerplate

### Khi nào scoped hợp lý hơn transient?

- Service có DbContext/UoW
- Cần shared operation context trong cùng request
- Có per-request cache nhỏ

### Khi nào transient hợp lý hơn scoped?

- Service hoàn toàn stateless, nhẹ, không giữ disposable state
- Không phụ thuộc scoped dependency

### Khi nào singleton hợp lý?

- Thread-safe
- Stateless hoặc immutable
- Không phụ thuộc scoped

---

## Checklist

- [ ] Registration nằm ở composition root/module registration đúng convention.
- [ ] Service dùng constructor injection.
- [ ] Lifetime được chọn theo behavior thực tế, không theo thói quen.
- [ ] Không có scoped -> singleton violation.
- [ ] Không dùng service locator trong business logic.
- [ ] Không `new` infrastructure dependency trong service.
- [ ] Nếu dùng scanning, convention đủ rõ và dễ trace.
- [ ] Nếu dùng background processing, scope được tạo đúng lifecycle.
- [ ] Config được bind qua options phù hợp, không rải string key.

---

## Things to Avoid

| Rule | Why |
| --- | --- |
| Dùng `IServiceProvider` trong service nghiệp vụ thường ngày | Biến dependency ẩn và khó test |
| Chọn singleton cho service có DbContext/UoW | Sai lifetime, dễ lỗi runtime |
| Dùng scanning khi naming/convention chưa ổn định | Khó trace, dễ đăng ký nhầm |
| Ép mọi service phải qua marker interface | Tăng ceremony không cần thiết |
| Đăng ký explicit toàn bộ khi repo cực lớn và pattern rất đều | Boilerplate quá nhiều |
| Tiêm quá nhiều dependency vào một class | Dấu hiệu SRP kém |
| Tạo scope thủ công trong service business bình thường | Sai boundary quản lý lifetime |

---

## Done when:
- Các service, repository và facade được đăng ký đúng vòng đời (Transient / Scoped / Singleton) tại Composition Root mà không bị lỗi Scoped-in-Singleton.

## Next step:
- Kiểm tra tính giải phóng và resolve của service container qua build hoặc chuyển sang cài đặt API/Controller (`code-api-design`).
