---
name: ops-project-discovery
description: "Quy trình khảo sát codebase tự động: quét cấu trúc solution, xác định tech stack, phát hiện vi phạm kiến trúc và lập danh mục tái sử dụng pattern trước khi code."
---

# Automated Project Discovery

Skill này cung cấp quy trình khảo sát tự động một repository phần mềm trước khi bắt tay vào code hoặc thiết kế. Mục tiêu là **hiểu đúng kiến trúc, nắm vững quy ước (conventions), phát hiện pattern có sẵn để tái sử dụng và tránh đẻ thêm pattern rác.**

---

## 1. Nguyên Tắc Cốt Lõi

1. **Không code khi chưa khảo sát**: Tránh trường hợp tự tạo mới một BaseService, BaseRepository, hoặc ApiResponse wrapper trong khi dự án đã có sẵn.
2. **Khảo sát theo phạm vi (Scope-based Discovery)**: Không quét toàn bộ repository một cách mù quáng; chỉ đào sâu vào các module, layer và dependencies liên quan trực tiếp đến task.
3. **Phát hiện xung đột sớm**: Nếu quy ước cũ và yêu cầu mới mâu thuẫn, ghi nhận ngay thành issue để làm rõ với người dùng.

---

## 2. Quy Trình Khảo Sát Tự Động 4 Bước (CLI Protocol)

Khi bắt đầu khảo sát một solution .NET / C#, Agent thực thi lần lượt 4 bước sau bằng các công cụ chuyên dụng:

### Bước 1: Khảo Sát Cấu Trúc Solution & Topology
Xác định cấu trúc tổng thể và các tầng kiến trúc của dự án:

```powershell
# Liệt kê tất cả project trong solution
dotnet sln list

# Kiểm tra xem có cấu hình chung không (Directory.Build.props, Directory.Packages.props)
Get-ChildItem -Path . -Filter "Directory.Build.*" -Recurse -Depth 2
```

- **Phân loại kiến trúc**:
  - *Clean Architecture / Onion*: Có các project `Domain`, `Application`, `Infrastructure`, `Web/Api`.
  - *Vertical Slice Architecture*: Các thư mục tổ chức theo `Features/<FeatureName>/...`.
  - *Modular Monolith*: Thư mục chia theo các `Modules/<ModuleName>/...`.

---

### Bước 2: Quét Tech Stack & Phiên Bản Thư Viện
Kiểm tra xem hệ thống đang dùng những công nghệ cốt lõi nào:

```powershell
# Quét danh sách package chính của solution hoặc project trọng tâm
dotnet list package --include-transitive | Select-String -Pattern "EntityFrameworkCore|Dapper|MediatR|MassTransit|AutoMapper|FluentValidation|Serilog|StackExchange.Redis"
```

- **ORM & Data Access**: EF Core, Dapper, hay Raw SQL?
- **Mapping**: AutoMapper, Mapster, hay manual mapping?
- **Validation**: FluentValidation hay DataAnnotations?
- **Messaging / Event**: MediatR, MassTransit, RabbitMQ, hay Redis Stream?
- **Logging**: Serilog, NLog, hay Microsoft.Extensions.Logging mặc định?

---

### Bước 3: Phát Hiện Rò Rỉ Kiến Trúc (Layer Leak Detection)
Đảm bảo chiều phụ thuộc của các tầng được giữ vững:

- **Quy tắc phụ thuộc chuẩn**:
  `Domain` $\leftarrow$ `Application` $\leftarrow$ `Infrastructure` & `Web/Api`.
- **Kiểm tra rò rỉ**:
  - Tầng `Domain` hoặc `Core` có bị trỏ tới `Infrastructure` hoặc `Microsoft.AspNetCore` không?
  - Dùng Grep để quét nhanh các reference sai:
    - Tìm kiếm `using Infrastructure` hoặc `using Microsoft.EntityFrameworkCore` bên trong project Domain/Core.

---

### Bước 4: Lập Danh Mục Tái Sử Dụng (Pattern Inventory)
Trước khi viết class mới, Agent bắt buộc phải quét các thành phần nền tảng có sẵn:

1. **Base Classes & Interfaces**:
   - Có `BaseEntity`, `AuditableEntity`, `AggregateRoot` không?
   - Có `IBaseService`, `IRepository<T>`, `IUnitOfWork` không?
2. **API & Response Conventions**:
   - Endpoint trả về `ApiResponse<T>`, `Result<T>`, hay trả trực tiếp DTO?
   - Quét mẫu tại một Controller hiện có để học cấu trúc.
3. **Exception Handling & Middleware Mapping (BẮT BUỘC ĐỐI CHIẾU)**:
   - Mở và đọc trực tiếp file Global Exception Middleware (ví dụ: `CustomExceptionHandlerMiddleware.cs`, `ExceptionMiddleware.cs`).
   - Xác định chính xác: Class Exception nào được Middleware bắt để ánh xạ ra mã HTTP 4xx (ví dụ `HttpCustomException` có thuộc tính `StatusCode`, hay `NotFoundException` kế thừa từ đâu)?
   - Cảnh báo: Nếu ném `CustomException` chung chung mà Middleware không cấu hình mapping, Middleware sẽ mặc định coi là unhandled error và trả mã **HTTP 500** ra ngoài client, phá vỡ hợp đồng Swagger `404 Not Found`.
4. **Current User & Context**:
   - Lấy thông tin user hiện tại qua `ICurrentUserService`, `IUserContext`, hay `ClaimsPrincipal`?

---

## 3. Mẫu Báo Cáo Khảo Sát Chuẩn (Discovery Artifact)

Sau khi hoàn thành khảo sát, Agent tổng hợp kết quả theo định dạng sau (hoặc ghi vào file brainstorm tương ứng):

```text
========================= DISCOVERY SUMMARY =========================
1. Kiến Trúc Solution:
   - Mô hình: Clean Architecture (.NET 8)
   - Projects: Core, Infrastructure, Web API, UnitTests

2. Tech Stack Chính:
   - Data Access: Entity Framework Core 8 + PostgreSQL
   - Mapping: AutoMapper với convention ProjectTo<TResponse>
   - Validation: FluentValidation tự động qua MediatR Pipeline Behavior
   - Logging: Serilog với Enricher (CorrelationId, UserId)

3. Pattern Có Sẵn Được Tái Sử Dụng:
   - Base Entity: src/Core/Common/BaseAuditableEntity.cs
   - Response Wrapper: src/Core/Models/ApiResponse.cs
   - Current User: src/Core/Interfaces/ICurrentUserProvider.cs
   - Repository: src/Infrastructure/Data/GenericRepository.cs

4. Quy Ước Bắt Buộc Ghi Nhận:
   - Mọi hàm async phải nhận CancellationToken.
   - Không query trực tiếp DbContext trong Controller; phải đi qua Service/Repository.
   - List query bắt buộc dùng ProjectTo để tối ưu câu lệnh SQL.

5. Rủi Ro / Xung Đột Phát Hiện:
   - Không có xung đột. Code mới sẽ kế thừa BaseAuditableEntity và tuân thủ ICurrentUserProvider.
=====================================================================
```

---

## 4. Xử Lý Xung Đột Quy Ước (Rule Conflict Protocol)

Nếu phát hiện yêu cầu mới mâu thuẫn với quy ước hiện tại của codebase, Agent không được tự ý phá vỡ quy ước.
Ví dụ: yêu cầu dùng Dapper trong dự án chuẩn hóa EF Core, hoặc yêu cầu bỏ ApiResponse wrapper.
Agent cần thực hiện các bước sau:

1. **Dừng lại, không tự tiện phá vỡ quy ước**.
2. **Báo cáo rõ ràng**:
   ```text
   ⚠️ XUNG ĐỘT QUY ƯỚC PHÁT HIỆN:
   - Quy ước hiện tại của Repo: [...]
   - Yêu cầu mới: [...]
   - Tác động: Có thể phá vỡ tính nhất quán của API contract hoặc kiến trúc tầng.
   - Đề xuất xử lý: [Lựa chọn A: Tuân thủ quy ước cũ; Lựa chọn B: Ngoại lệ cho task này]
   ```
3. Chờ người dùng xác nhận hướng đi trước khi thiết kế giải pháp.

## Done when:
- Bản tóm tắt khảo sát kiến trúc, tech stack và danh mục pattern tái sử dụng đã được lập.

## Next step:
- Chuyển sang bước phân tích giải pháp (`ops-solution-design`) hoặc lập requirement/plan.
