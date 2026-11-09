# BA Documents

Thư mục này chứa tài liệu nghiệp vụ do BA cung cấp. Mục tiêu là biến tài liệu BA lớn thành các BA docs nhỏ, rõ module/feature/action/rule để AIAgent đọc đúng phần nghiệp vụ trước khi brainstorm, requirement, plan hoặc implement.

## Luồng Chuẩn Khi User Cung Cấp BA Docs Lớn

Khi user đưa một tài liệu BA đầy đủ gồm nhiều module/CRUD/rule, AIAgent không được nhét nguyên cục vào một file duy nhất. Phải làm theo luồng:

```text
BA source lớn
  -> đọc toàn bộ để hiểu phạm vi
  -> xác định module/domain
  -> tách thành feature/action nhỏ có thể plan/test riêng
  -> gắn business rules/AC liên quan vào từng BA doc nhỏ
  -> tạo split index để trace từ source gốc sang file nhỏ
  -> user review/xác nhận nếu có câu hỏi hoặc split chưa chắc
```

Ví dụ nếu BA source có CRUD Product + CRUD User + rules liên quan:

```text
docs/ba/product/product-create-ba.md
docs/ba/product/product-update-ba.md
docs/ba/product/product-delete-ba.md
docs/ba/user/user-create-ba.md
docs/ba/user/user-update-ba.md
docs/ba/<source-slug>-split-index.md
```

Không tách máy móc nếu action quá nhỏ và không có rule/test riêng, nhưng không gom nhiều module hoặc nhiều rule phức tạp vào một file lớn. Trước khi tạo file, phải xác định `artifact-group-slug` cho từng phần nhỏ để các artifact sau này có cùng prefix.

## Naming Chung

Mọi BA doc nhỏ và artifact phát sinh sau đó phải dùng cùng `artifact-group-slug` ở đầu tên file. Xem chuẩn tại `docs/ARTIFACT_NAMING.md`.

Ví dụ cùng nhóm `media-owner-create`:

```text
docs/ba/media-owner/media-owner-create-ba.md
docs/brainstorms/media-owner-create-brainstorm.md
docs/requirements/media-owner-create-requirement.md
docs/plans/media-owner-create-plan.md
docs/Test/media-owner-create-test-guide.md
docs/new_flows/media-owner-create-new-flow.md
docs/report/media-owner-create-delivery-report-YYYY-MM-DD.md
```
## Template Bắt Buộc

- BA doc nhỏ: `docs/ba/template-ba-module.md`.
- Bản đồ tách BA source lớn: `docs/ba/template-ba-split-index.md`.

## Cách Đặt File BA Nhỏ

```text
docs/ba/<module-or-domain>/<artifact-group-slug>-ba.md
docs/ba/<module-or-domain>/<module-or-domain>-overview-ba.md
```

Quy tắc:

- Dùng `kebab-case`, không dấu, không khoảng trắng.
- `<module-or-domain>` là domain/module nghiệp vụ, ví dụ `product`, `user`, `order`.
- `<artifact-group-slug>` phải bắt đầu bằng domain/action cố định, ví dụ `product-create`, `order-approve`, `media-owner-create`. Nếu có nhiều BA source/rule trùng domain/action, thêm UC/TASK/phase/source ở cuối, ví dụ `media-owner-create-uc26`.
- Tên file nên thể hiện đúng phần nghiệp vụ, không đặt chung như `ba.md`, `requirement.md`, `note.md`.
- Nếu BA cập nhật cùng module/feature, cập nhật file hiện có và changelog thay vì tạo bản gần giống; nếu là UC/phase/scope khác thì tạo slug mới có suffix nguồn/scope để không lẫn với file cũ.

## Tiêu Chí Tách File

Tách thành file BA riêng khi có một trong các dấu hiệu:

- Khác module/domain.
- Khác actor/role/permission.
- Khác action/use case như create/update/delete/approve/cancel/import/export.
- Có business rules riêng.
- Có calculation/decision logic riêng.
- Có state transition/lifecycle riêng.
- Có API/consumer/report/notification/audit riêng.
- Có thể lên requirement/plan/test độc lập.

Có thể giữ chung trong một overview BA khi nội dung chỉ là thuật ngữ, context, actor chung hoặc rule global dùng nhiều feature.

## AIAgent Đọc Như Thế Nào Khi Làm Một Chức Năng

Khi user yêu cầu làm một chức năng cụ thể, ví dụ `tạo sản phẩm`, AIAgent phải:

1. Tìm BA docs đúng feature/action trong `docs/ba/product/product-create-ba.md` hoặc file gần nhất.
2. Nếu không có file cụ thể, đọc overview module như `docs/ba/product/product-overview-ba.md` nếu tồn tại.
3. Đọc split index liên quan để biết source gốc, dependency và cross-cutting rules.
4. Chỉ sau đó mới tạo/cập nhật `docs/brainstorms`, `docs/requirements`, `docs/plans`, `docs/risks`.
5. Nếu không tìm thấy BA docs, ghi rõ `Không tìm thấy BA source liên quan` trong brainstorm/report và hỏi user nếu nghiệp vụ không đủ rõ.

## Relationship Với Artifact Khác

- `docs/ba/*`: nguồn nghiệp vụ raw/chuẩn từ BA, đã tách nhỏ theo module/feature/action.
- `docs/brainstorms/*`: phân tích của AIAgent dựa trên BA docs + code/rule.
- `docs/requirements/*`: requirement đã được chuẩn hóa từ BA/user discussion.
- `docs/plans/*`: plan implement từ requirement/brainstorm.
- `docs/risks/*`: risk/open decision phát hiện trong BA/brainstorm/plan.
- `docs/old_flows/*`: flow cũ cần đọc nếu task sửa/migrate behavior có sẵn.
- `docs/Test/*`: test guide/evidence sau khi implement.
- `docs/new_flows/*`: flow thật sau khi implement.
- `docs/report/*`: trạng thái delivery.

## Checklist Khi Import BA Source Lớn

- [ ] Đã đọc toàn bộ BA source để hiểu phạm vi.
- [ ] Đã xác định module/domain/action.
- [ ] Đã tạo BA docs nhỏ bằng `template-ba-module.md`.
- [ ] Đã tạo split index bằng `template-ba-split-index.md`.
- [ ] Rule liên quan được gắn vào đúng BA doc nhỏ.
- [ ] Cross-cutting rules/dependencies/open questions được ghi trong split index.
- [ ] Không còn file BA lớn duy nhất chứa nhiều module/CRUD độc lập mà không có bản tách nhỏ.
