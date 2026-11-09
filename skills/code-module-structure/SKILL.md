---
name: code-module-structure
description: Chuẩn hóa cách tạo/tách module, thư mục và file theo bounded context/layer hiện có. Load khi scaffold feature mới, tách module, di chuyển service/request/response/entity/controller, hoặc thấy code bị gom chung vào module tên quá rộng.
---

# Module Structure

Skill này giữ code theo bounded context rõ ràng. Không gom nhiều nghiệp vụ có lifecycle khác nhau vào module tổng kiểu `Integration`, `Common`, `Management`, `Sync`, `CoreFeature` chỉ vì chúng cùng liên quan một flow.

## Project Binding Section

Luôn ưu tiên cấu trúc thật của repo đích. Pattern tham chiếu chung:

```text
src/
  Core/
  Infrastructure/
    Facades/
    Modules/
      <ModuleName>/
        Entities/
        Requests/
        Responses/
        Services/
        Validations/
        Mappings/
        Settings/
        BackgroundJobs/
        Seeders/
  Web/
    Controllers/
      <ModuleName>/
        <Resources>Controller.cs
```

Không phải module nào cũng cần mọi thư mục. Chỉ tạo thư mục khi có file thật.

## Bounded Context Trước, Integration Name Sau

Đặt tên module theo noun nghiệp vụ chính, không theo tên hệ thống ngoài nếu module chứa nhiều nghiệp vụ.

Ví dụ generic:

| Nhu cầu | Module đúng hơn | Tránh |
|---|---|---|
| User, role, auth profile | `Users` hoặc module auth hiện có | `CommonUsers` |
| Product/catalog data | `Products`, `Catalogs` hoặc module domain hiện có | `CommonData` |
| Order/booking/reservation | `Orders`, `Bookings`, `Reservations` theo domain thật | `Management` |
| Payment/refund | `Payments`, `Refunds` | `Integration` chứa mọi thứ |
| Notification/email/push | `Notifications` hoặc channel module hiện có | `Common` |
| External system transport | `<Target>Clients`, `<Domain>Gateways`, `<Domain>ServiceBuses` | `Integration` chứa mọi adapter |
| Sync job cho một domain | Module domain đó hoặc `<Domain>Sync` nếu có lifecycle riêng | `Sync` chứa mọi sync |

Nếu một feature có cả domain data và transport ra ngoài, tách rõ:

- Domain module: module sở hữu entity/rule nghiệp vụ.
- Transport module: client/gateway/service bus nếu transport có lifecycle/config/retry riêng.

## Câu Hỏi Bắt Buộc Trước Khi Tạo Module

1. Module này đại diện cho noun nghiệp vụ nào?
2. Entity/service/API của nó có lifecycle riêng không?
3. Có module hiện có nào đã sở hữu noun này chưa?
4. Đây là domain logic hay transport/integration boundary?
5. Nếu đặt tên module tổng, sau này có phải tách lại thành nhiều module nhỏ không?

Nếu câu 5 là `Có`, phải tách ngay từ đầu.

## Khi Tạo Module Mới

1. Inspect module/controller/service hiện có để tìm pattern tương tự.
2. Chọn tên module cụ thể theo bounded context, theo naming convention repo.
3. Đặt entity/request/response/service/validation vào module sở hữu domain.
4. Controller/API đặt theo convention layer hiện có.
5. Shared helper thật sự dùng nhiều module mới đặt trong abstraction/helper chung hiện có.
6. Nếu feature chạm nhiều module, tạo file ở từng module tương ứng thay vì gom vào một module tổng.

## File Placement

| Loại file | Vị trí tham chiếu |
|---|---|
| Entity/model + ORM configuration | Module domain sở hữu entity/model |
| Create/update/search request | Folder request/input theo convention module |
| API/service response | Folder response/output theo convention module |
| Service/use case | Folder service/application theo convention module |
| Validator | Folder validations/validators theo convention repo |
| Mapping profile | Folder mappings nếu repo dùng mapper |
| Options/settings/startup binding | Folder settings/configuration nếu repo có |
| Background job/worker | Folder jobs/background workers theo module sở hữu behavior |
| Seeder | Folder seeders nếu repo có |
| Controller/endpoint | API/Web/controller layer theo convention repo |

## Tách Module Khi Nào

Tách module riêng khi có ít nhất một dấu hiệu:

- Có entity/service/API lifecycle riêng.
- Có request/response/rule nghiệp vụ riêng.
- Có integration boundary riêng.
- Có background job hoặc state transition riêng.
- Tên module tổng đang chứa nhiều bounded context không liên quan.
- Một controller/service bắt đầu thao tác nhiều noun nghiệp vụ không cùng lifecycle.

Không tách module chỉ vì thêm một helper nhỏ hoặc DTO dùng nội bộ.

## Migration Rule

- Agent không tự tạo migration file.
- Agent chỉ sửa entity/config/schema code khi task yêu cầu và ghi rõ trong report/test guide rằng user cần tự chạy lệnh migration để sinh migration file.
- Không đặt migration generated files vào module thủ công.

## Things To Avoid

- Không gom nhiều bounded context vào một module tổng chỉ vì cùng liên quan một flow hoặc hệ thống ngoài.
- Không tạo module tên `Integration`, `Common`, `General`, `Management`, `Sync` nếu bên trong có nhiều bounded context.
- Không đặt controller/API endpoint sai layer.
- Không để request/response/API contract sai convention repo.
- Không tạo thư mục rỗng.
- Không copy code shared giữa module; rút về helper/facade/abstraction khi có reuse thật.

## Checklist

- [ ] Đã kiểm tra module hiện có.
- [ ] Module name là noun nghiệp vụ cụ thể.
- [ ] Không dùng tên tổng để chứa nhiều bounded context.
- [ ] File đặt đúng layer/convention repo.
- [ ] Không tạo thư mục rỗng.
- [ ] Controller/endpoint mỏng nếu repo có service/use-case layer.
- [ ] Request/response/validation không gom chung sai context.
- [ ] Nếu thay đổi schema, report ghi user tự sinh migration.
- [ ] Nếu tách module hoặc đổi behavior, cập nhật `docs/new_flows` và report.
