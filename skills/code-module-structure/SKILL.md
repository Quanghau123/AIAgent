---
name: code-module-structure
description: "Cẩm nang tổ chức cấu trúc Module và Bounded Context: quy tắc phân tầng Clean Architecture, bố trí thư mục chuẩn mực và ngăn chặn module rác."
---

# Architecture & Module Structure Playbook

Skill này cung cấp quy chuẩn phân chia thư mục, tổ chức Bounded Context và kiểm soát chiều phụ thuộc trong các dự án .NET/C#. Mục tiêu cốt lõi: **Giữ mã nguồn mạch lạc, dễ mở rộng và ngăn chặn các thư mục "thùng rác" kiểu Common/Shared.**

---

## 1. Quy Tắc Phụ Thuộc Bất Biến (The Dependency Rule)

Trong kiến trúc Clean Architecture hoặc Onion Architecture, chiều mũi tên phụ thuộc chỉ được phép đi **TỪ NGOÀI VÀO TRONG**:

```text
  [ Web / API Controllers ]  ───┐
                                 ├──► [ Application Layer ] ───► [ Domain / Core ]
  [ Infrastructure / Facades ] ──┘
```

- **Domain / Core (Tâm)**:
  - Chỉ chứa Entities, Value Objects, Domain Exceptions, Repository Interfaces.
  - **Tuyệt đối không tham chiếu** tới Entity Framework Core, ASP.NET Core hay thư viện ngoài.
- **Application Layer**:
  - Chứa Use Cases, Command/Query Handlers, DTOs, FluentValidators, Service Interfaces.
  - Phụ thuộc vào Domain, không phụ thuộc vào Web hay Database Driver cụ thể.
- **Infrastructure Layer**:
  - Triển khai cụ thể DbContext, Repositories, External Clients (S3, Redis, Mailer).
- **Web / API Layer**:
  - Controllers, Middlewares, Program.cs (Composition Root).

---

## 2. Tổ Chức Module Theo Bounded Context Chuẩn

Mỗi Module phải đại diện cho một danh từ nghiệp vụ cụ thể (Noun). Cấu trúc một Module hoàn chỉnh:

```text
src/
  Core/
    Entities/
      <Entity>.cs
    Interfaces/
      I<Entity>Repository.cs
  Infrastructure/
    Modules/
      <ModuleName>/
        Requests/           # DTO đầu vào (Commands / Queries)
          Create<Entity>Request.cs
        Responses/          # DTO đầu ra
          <Entity>Response.cs
        Services/           # Application Services / Use Cases
          <Entity>Service.cs
        Validations/        # FluentValidation classes
          Create<Entity>RequestValidator.cs
        Mappings/           # AutoMapper Profiles
          <Entity>MappingProfile.cs
        BackgroundJobs/     # Workers định kỳ của riêng module
          <Entity>CleanupWorker.cs
  Web/
    Controllers/
      <ModuleName>/
        <EntityPlural>Controller.cs
```

---

## 3. Chống Bệnh "Module Thùng Rác" (Generic Junk Modules)

### Những cái tên cấm kỵ:
Tuyệt đối không gom các nghiệp vụ có vòng đời khác nhau vào các module có tên mơ hồ như:
- `Common` / `General`
- `Integration` (chứa từ Payment, Email đến SMS)
- `Management` / `Sync`

### Cách tách đúng theo Bounded Context:
| Nghiệp vụ | Module sai lầm | Module chuẩn xác |
|---|---|---|
| Người dùng, Quyền, Token | `Common` / `CoreFeature` | `Identity` hoặc `Users` |
| Sản phẩm, Danh mục, Biến thể | `CommonData` | `Catalog` hoặc `Products` |
| Thanh toán VNPAY, MoMo | `Integration` | `Payments` |
| Gửi Email, SMS, Webhook | `Common` | `Notifications` |
| Đồng bộ kho từ ERP | `Sync` | `InventorySync` hoặc `Warehouses` |

---

## 4. Khi Nào Cần Tách Một Module Mới?

Tách thành một module độc lập khi thỏa mãn ít nhất một trong các điều kiện sau:
1. **Vòng đời độc lập**: Nghiệp vụ đó có thể thay đổi hoặc mở rộng mà không ảnh hưởng tới các module khác.
2. **Sở hữu Database Entity riêng**: Module có bảng và mô hình dữ liệu riêng biệt.
3. **Có quy tắc phân quyền riêng**: Ví dụ module `Billing` có quyền truy cập tách biệt hoàn toàn với `PublicCatalog`.

---

## 5. Quy Tắc Sinh Migration (Migration Safety Rule)

- **AI Agent không bao giờ tự ý tạo hoặc chạy migration**:
  - Không tự gõ `dotnet ef migrations add` hay `dotnet ef database update` nếu người dùng chưa yêu cầu rõ ràng.
- **Bàn giao qua Migration Note**:
  - Khi sửa Entity hoặc cấu hình Fluent API, Agent chỉ cập nhật mã nguồn C#.
  - Agent ghi rõ vào báo cáo: *"Đã thay đổi Schema của bảng X. Người dùng vui lòng chạy lệnh migration để sinh file."*

---

## 6. Checklist Tự Kiểm Tra Cấu Trúc Module

- [ ] Tên module có phải là danh từ nghiệp vụ cụ thể không?
- [ ] Tầng Domain/Core có bị dính tham chiếu tới Infrastructure hoặc Web không?
- [ ] Controller có mỏng (Thin Controller) và ủy quyền xử lý cho Service không?
- [ ] Thư mục trong module có chứa file thực sự (không tạo thư mục rỗng)?
- [ ] Có bị tạo các thư mục rác kiểu `Common` hay `Shared` không?

## Done when:
- Các file được đặt đúng tầng kiến trúc và module đại diện cho đúng Bounded Context nghiệp vụ.

## Next step:
- Chuyển sang định nghĩa chi tiết Entity & Persistence (`code-ef-core`), Repository (`code-repository`) và Service DI (`code-dependency-injection`).
