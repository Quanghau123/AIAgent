# BA Module/Feature Template

> Copy file này khi thêm tài liệu BA nhỏ cho một module/feature/action cụ thể. Không sửa trực tiếp template trừ khi muốn đổi chuẩn cho toàn bộ AIAgent.

## File Naming

Mọi artifact liên quan cùng một chức năng phải dùng chung `artifact-group-slug` ở đầu tên file. Xem `docs/ARTIFACT_NAMING.md`.

```text
docs/ba/<module-or-domain>/<artifact-group-slug>-ba.md
```

Ví dụ: `docs/ba/media-owner/media-owner-create-ba.md`.

## Splitting Rule

Một file BA nhỏ nên đại diện cho một module/feature/action có thể lên requirement/plan/test độc lập. Không nhét nhiều CRUD/module độc lập vào cùng một file. Nếu source BA lớn có nhiều phần, tạo thêm `docs/ba/<source-slug>-split-index.md` theo `docs/ba/template-ba-split-index.md`.

---

# BA: <Module/Feature/Action Name>

## Metadata

- **File:** `docs/ba/<module-or-domain>/<artifact-group-slug>-ba.md`
- **Artifact group slug:** `<artifact-group-slug>`
- **Ngày tạo:** `YYYY-MM-DD`
- **Ngày cập nhật:** `YYYY-MM-DD`
- **Status:** `<Draft / Active / Updated / Deprecated>`
- **Module/domain:** `<module/domain>`
- **Feature/action:** `<feature/action>`
- **BA/source owner:** `<tên người/nhóm hoặc N/A>`
- **Version/source link:** `<version/link hoặc N/A>`
- **Liên quan TASK-ID:** `<TASK-ID hoặc N/A>`

## 1. Business Context

- **Vấn đề nghiệp vụ:** `<problem>`
- **Mục tiêu nghiệp vụ:** `<business goal>`
- **Giá trị kỳ vọng:** `<value/outcome>`
- **Đối tượng sử dụng:** `<actor/user role/system>`
- **Tần suất/quy mô sử dụng:** `<volume/frequency hoặc N/A>`

## 2. Scope

### In Scope

- `<hạng mục thuộc phạm vi>`

### Out Of Scope

- `<hạng mục ngoài phạm vi hoặc N/A>`

## 3. Actors / Roles / Permissions

| Actor/Role/System | Mục tiêu | Quyền/hạn chế | Ghi chú |
|---|---|---|---|
| `<actor>` | `<goal>` | `<permission/constraint>` | `<note>` |

## 4. Business Flow

### Happy Path

1. `<bước nghiệp vụ 1>`
2. `<bước nghiệp vụ 2>`
3. `<bước nghiệp vụ 3>`

### Alternative / Exception Flow

| Tình huống | Điều kiện | Hệ thống cần xử lý | Kết quả mong đợi |
|---|---|---|---|
| `<case>` | `<condition>` | `<handling>` | `<result>` |

## 5. Business Rules

| Rule ID | Rule | Điều kiện áp dụng | Kết quả khi đúng | Kết quả khi vi phạm | Ưu tiên |
|---|---|---|---|---|---|
| `BR-001` | `<rule>` | `<condition>` | `<expected>` | `<error/state>` | `<Must/Should/Could>` |

## 6. Data / Fields / Terminology

| Thuật ngữ/Field | Định nghĩa nghiệp vụ | Kiểu/format nếu có | Bắt buộc | Ghi chú |
|---|---|---|---|---|
| `<term/field>` | `<meaning>` | `<format>` | `<Có/Không>` | `<note>` |

## 7. State / Lifecycle

| Trạng thái | Ý nghĩa | Ai/cái gì tạo ra | Có thể chuyển sang | Ghi chú |
|---|---|---|---|---|
| `<state hoặc N/A>` | `<meaning>` | `<actor/system>` | `<next states>` | `<note>` |

## 8. Calculation / Formula / Decision Logic

| Logic | Công thức/quy tắc | Input | Output | Rounding/edge case |
|---|---|---|---|---|
| `<logic hoặc N/A>` | `<formula/rule>` | `<input>` | `<output>` | `<edge>` |

## 9. Validation / Constraint

| Constraint | Khi nào check | Message/error mong muốn | Ghi chú |
|---|---|---|---|
| `<constraint>` | `<create/update/approve/etc>` | `<message>` | `<note>` |

## 10. Integration / External Dependency

| System/Dependency | Vai trò nghiệp vụ | Input/Output | Khi lỗi thì sao | Ghi chú |
|---|---|---|---|---|
| `<system hoặc N/A>` | `<role>` | `<I/O>` | `<fallback/error>` | `<note>` |

## 11. Reporting / Notification / Audit

- **Report cần có:** `<report hoặc N/A>`
- **Notification cần gửi:** `<notification hoặc N/A>`
- **Audit/log cần lưu:** `<audit hoặc N/A>`
- **SLA/thời gian xử lý:** `<SLA hoặc N/A>`

## 12. Acceptance Criteria

| AC ID | Acceptance Criteria | Cách kiểm chứng nghiệp vụ | Priority |
|---|---|---|---|
| `AC-001` | `<criteria>` | `<manual/example>` | `<Must/Should/Could>` |

## 13. Examples / Scenarios

### Example 1: <Tên scenario>

- **Input:** `<input>`
- **Điều kiện:** `<condition>`
- **Expected result:** `<result>`

### Example 2: <Tên scenario hoặc N/A>

- **Input:** `<input>`
- **Điều kiện:** `<condition>`
- **Expected result:** `<result>`

## 14. Open Questions / Decisions Needed

| Câu hỏi/quyết định | Ảnh hưởng | Người quyết định | Deadline/Status |
|---|---|---|---|
| `<question hoặc N/A>` | `<impact>` | `<owner>` | `<status>` |

## 15. Change Log

| Ngày | Người cập nhật | Thay đổi | Lý do |
|---|---|---|---|
| `YYYY-MM-DD` | `<name>` | `<change>` | `<reason>` |

## 16. AIAgent Reading Notes

- **Module/feature keywords:** `<keywords để search>`
- **Files/artifacts liên quan:** `<docs/requirements/... hoặc N/A>`
- **Nghiệp vụ bắt buộc không được bỏ qua:** `<rules quan trọng>`
- **Phần chưa rõ cần hỏi user/BA:** `<open questions>`

## 17. Checklist Trước Khi Lưu

- [ ] Tên file đúng `docs/ba/<module-or-domain>/<artifact-group-slug>-ba.md`.
- [ ] Dùng cùng `artifact-group-slug` với brainstorm/requirement/plan/test/new_flow/report liên quan.
- [ ] Một file chỉ chứa một module/feature/action đủ nhỏ để plan/test độc lập.
- [ ] Có metadata và status.
- [ ] Có business context, scope, actors.
- [ ] Có happy path và exception flow.
- [ ] Có business rules với ID rõ ràng.
- [ ] Có data/terminology quan trọng.
- [ ] Có state/lifecycle hoặc `N/A`.
- [ ] Có calculation/decision logic nếu liên quan.
- [ ] Có validation/constraint.
- [ ] Có integration/dependency hoặc `N/A`.
- [ ] Có reporting/notification/audit nếu liên quan.
- [ ] Có acceptance criteria.
- [ ] Có examples/scenarios.
- [ ] Có open questions/decisions hoặc `N/A`.
- [ ] Có keywords để AIAgent tìm lại đúng module/feature.
