# Artifact Naming Convention

Mục tiêu của file này là giúp AIAgent và user tìm đúng các artifact liên quan tới cùng một chức năng bằng cách nhìn tên file.

## Artifact Group Slug

Mỗi chức năng/task nhỏ phải có một `artifact-group-slug` cố định và đặt ở đầu tên mọi file liên quan.

```text
<domain-or-module>-<feature-or-action>[-<source-or-scope>]
```

Ví dụ:

```text
order-create
order-list
order-update
order-delete
product-create
user-update-permission
```

Quy tắc:

- Dùng `kebab-case`, không dấu, không khoảng trắng.
- Chỉ dùng chữ thường `a-z`, số `0-9` và dấu gạch ngang `-`.
- Không dùng `..`, `/`, `\`, path tuyệt đối, ký tự control hoặc ký tự shell đặc biệt trong slug.
- Nếu slug do user đưa vào không hợp lệ, phải dừng và hỏi user nhập lại; không tự dùng slug đó để đọc/ghi file.
- Phải đủ cụ thể để phân biệt với tài liệu BA/rule khác; nếu có nguy cơ trùng, thêm UC/TASK/phase/source ở cuối slug.
- Với CRUD, action nên đứng sau domain: `order-create`, `product-update`.
- Với rule dùng chung nhiều action, dùng suffix rõ: `order-validation-rule`, `order-permission-rule`.
- Không dùng tên mơ hồ như `order`, `create`, `rule`, `phase-1` nếu không có thêm context.
- Giữ phần domain/action ở đầu tên file để khi search `order-create` có thể thấy toàn bộ BA/brainstorm/requirement/plan/test/report liên quan.


## Khi Có Nhiều BA Source Hoặc Rule Trùng Nhau

Nếu user bổ sung tài liệu BA/rule thứ 2 có cùng domain/action với tài liệu trước đó, không tạo file tên chung làm lẫn dữ liệu cũ và mới.

Quy tắc chọn tên:

- Nếu tài liệu mới là cập nhật trực tiếp cho cùng chức năng: cập nhật artifact hiện có cùng `artifact-group-slug`.
- Nếu tài liệu mới là scope khác, UC khác, phase khác hoặc rule khác: tạo `artifact-group-slug` mới bằng cách thêm source/scope ở cuối.
- Luôn giữ prefix domain/action ở đầu để dễ search theo chức năng.

Ví dụ:

```text
order-create-v2-ba.md
order-create-v2-requirement.md
order-create-v2-plan.md
order-create-v2-test-guide.md

order-create-uc31-ba.md
order-create-uc31-requirement.md
order-create-uc31-plan.md
order-create-uc31-test-guide.md
```

Nếu một rule dùng chung cho nhiều action, dùng slug riêng cho rule đó và liên kết ngược tới các action liên quan trong phần metadata của từng artifact:

```text
order-validation-rule-v2-ba.md
order-permission-rule-v2-ba.md
```

## File Naming Theo Artifact Group

Artifact dự án phải nằm trong repository dự án. Dùng một `artifact-group-slug` an toàn chung cho mọi file thuộc cùng tính năng:

```text
docs/<artifact-type>/<artifact-group-slug>-<artifact-type-suffix>.md
```

Nếu repository cần thư mục phân nhóm riêng, owner phải xác định convention local trong project copy. Không dùng identifier của một dự án khác làm ví dụ public.

Với cùng một chức năng `order-create-v2`, các file nên có cùng prefix:

```text
docs/ba/order-create-v2-ba.md
docs/brainstorms/order-create-v2-brainstorm.md
docs/requirements/order-create-v2-requirement.md
docs/risks/order-create-v2-risk.md
docs/plans/order-create-v2-plan.md
docs/old_flows/order-create-v2-old-flow.md
docs/Test/order-create-v2-test-guide.md
docs/new_flows/order-create-v2-new-flow.md
docs/report/order-create-v2-delivery-report-YYYY-MM-DD.md
```

Nhờ vậy khi user hoặc AIAgent search `order-create`, sẽ thấy toàn bộ artifact cùng nhóm.

## Khi Tách BA Source Lớn

Khi user đưa BA source lớn, AIAgent phải chọn `artifact-group-slug` cho từng phần nhỏ trước khi tạo file.

Ví dụ một nguồn có Order CRUD:

```text
docs/ba/order-split-index.md
docs/ba/order-list-ba.md
docs/ba/order-create-ba.md
docs/ba/order-detail-ba.md
docs/ba/order-update-ba.md
docs/ba/order-delete-ba.md
docs/ba/order-validation-rule-ba.md
docs/ba/order-permission-rule-ba.md
```

## Lookup Rule

Khi user yêu cầu làm một chức năng:

1. Xác định `artifact-group-slug` từ yêu cầu, BA docs hoặc TASK-ID.
2. Search slug đó trong đúng nhóm `docs/<artifact-type>/` liên quan.
3. Đọc theo thứ tự: `docs/ba/` -> `docs/brainstorms/` -> `docs/requirements/` -> `docs/risks/` -> `docs/old_flows/` nếu cần -> `docs/plans/` -> code/test artifacts.
4. Nếu không tìm thấy slug, search theo module/domain/action gần nhất và hỏi user nếu có nhiều kết quả.
5. Chỉ search toàn bộ `docs/` khi user yêu cầu rõ “audit toàn bộ project docs” hoặc cho phép mở rộng phạm vi.

## Checklist

- [ ] Mọi artifact của cùng chức năng dùng cùng `artifact-group-slug` ở đầu tên file.
- [ ] `PROJECT_KEY` và `artifact-group-slug` đã được validate an toàn trước khi tạo path.
- [ ] BA docs nhỏ không dùng tên đảo khó tìm như `create-order-ba.md`; ưu tiên `order-create-ba.md`.
- [ ] Report/test/new-flow/plan/requirement dùng cùng prefix.
- [ ] Split index map rõ BA source lớn sang các artifact-group-slug nhỏ.
