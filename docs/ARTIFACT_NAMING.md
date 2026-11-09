# Artifact Naming Convention

Mục tiêu của file này là giúp AIAgent và user tìm đúng các artifact liên quan tới cùng một chức năng bằng cách nhìn tên file.

## Artifact Group Slug

Mỗi chức năng/task nhỏ phải có một `artifact-group-slug` cố định và đặt ở đầu tên mọi file liên quan.

```text
<domain-or-module>-<feature-or-action>[-<source-or-scope>]
```

Ví dụ:

```text
media-owner-create
media-owner-list
media-owner-update
media-owner-delete
product-create
user-update-permission
```

Quy tắc:

- Dùng `kebab-case`, không dấu, không khoảng trắng.
- Chỉ dùng chữ thường `a-z`, số `0-9` và dấu gạch ngang `-`.
- Không dùng `..`, `/`, `\`, path tuyệt đối, ký tự control hoặc ký tự shell đặc biệt trong slug.
- Nếu slug do user đưa vào không hợp lệ, phải dừng và hỏi user nhập lại; không tự dùng slug đó để đọc/ghi file.
- Phải đủ cụ thể để phân biệt với tài liệu BA/rule khác; nếu có nguy cơ trùng, thêm UC/TASK/phase/source ở cuối slug.
- Với CRUD, action nên đứng sau domain: `media-owner-create`, `product-update`.
- Với rule dùng chung nhiều action, dùng suffix rõ: `media-owner-device-rule`, `media-owner-permission-rule`.
- Không dùng tên mơ hồ như `media-owner`, `create`, `rule`, `phase-1` nếu không có thêm context.
- Giữ phần domain/action ở đầu tên file để khi search `media-owner-create` có thể thấy toàn bộ BA/brainstorm/requirement/plan/test/report liên quan.


## Khi Có Nhiều BA Source Hoặc Rule Trùng Nhau

Nếu user bổ sung tài liệu BA/rule thứ 2 có cùng domain/action với tài liệu trước đó, không tạo file tên chung làm lẫn dữ liệu cũ và mới.

Quy tắc chọn tên:

- Nếu tài liệu mới là cập nhật trực tiếp cho cùng chức năng: cập nhật artifact hiện có cùng `artifact-group-slug`.
- Nếu tài liệu mới là scope khác, UC khác, phase khác hoặc rule khác: tạo `artifact-group-slug` mới bằng cách thêm source/scope ở cuối.
- Luôn giữ prefix domain/action ở đầu để dễ search theo chức năng.

Ví dụ:

```text
media-owner-create-uc26-ba.md
media-owner-create-uc26-requirement.md
media-owner-create-uc26-plan.md
media-owner-create-uc26-test-guide.md

media-owner-create-uc31-ba.md
media-owner-create-uc31-requirement.md
media-owner-create-uc31-plan.md
media-owner-create-uc31-test-guide.md
```

Nếu một rule dùng chung cho nhiều action, dùng slug riêng cho rule đó và liên kết ngược tới các action liên quan trong phần metadata của từng artifact:

```text
media-owner-device-rule-uc26-ba.md
media-owner-permission-rule-uc26-ba.md
```

## File Naming Theo Artifact Group

Artifact dự án phải nằm trong repository dự án. Dùng một `artifact-group-slug` an toàn chung cho mọi file thuộc cùng tính năng:

```text
docs/<artifact-type>/<artifact-group-slug>-<artifact-type-suffix>.md
```

Nếu repository cần thư mục phân nhóm riêng, owner phải xác định convention local trong project copy. Không dùng identifier của một dự án khác làm ví dụ public.

Với cùng một chức năng `media-owner-create-uc26`, các file nên có cùng prefix:

```text
docs/ba/media-owner-create-uc26-ba.md
docs/brainstorms/media-owner-create-uc26-brainstorm.md
docs/requirements/media-owner-create-uc26-requirement.md
docs/risks/media-owner-create-uc26-risk.md
docs/plans/media-owner-create-uc26-plan.md
docs/old_flows/media-owner-create-uc26-old-flow.md
docs/Test/media-owner-create-uc26-test-guide.md
docs/new_flows/media-owner-create-uc26-new-flow.md
docs/report/media-owner-create-uc26-delivery-report-YYYY-MM-DD.md
```

Nhờ vậy khi user hoặc AIAgent search `media-owner-create`, sẽ thấy toàn bộ artifact cùng nhóm.

## Khi Tách BA Source Lớn

Khi user đưa BA source lớn, AIAgent phải chọn `artifact-group-slug` cho từng phần nhỏ trước khi tạo file.

Ví dụ một nguồn có Media Owner CRUD:

```text
docs/ba/media-owner-split-index.md
docs/ba/media-owner-list-ba.md
docs/ba/media-owner-create-ba.md
docs/ba/media-owner-detail-ba.md
docs/ba/media-owner-update-ba.md
docs/ba/media-owner-delete-ba.md
docs/ba/media-owner-device-rule-ba.md
docs/ba/media-owner-permission-rule-ba.md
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
- [ ] BA docs nhỏ không dùng tên đảo khó tìm như `create-media-owner-ba.md`; ưu tiên `media-owner-create-ba.md`.
- [ ] Report/test/new-flow/plan/requirement dùng cùng prefix.
- [ ] Split index map rõ BA source lớn sang các artifact-group-slug nhỏ.
