# BA Split Index Template

> Copy file này khi AIAgent nhận một tài liệu BA lớn và cần tách thành nhiều BA docs nhỏ theo module/feature/task. Không sửa trực tiếp template trừ khi muốn đổi chuẩn cho toàn bộ AIAgent.

## File Naming

```text
docs/ba/<source-slug>-split-index.md
```

Quy tắc:

- Dùng `kebab-case`, không dấu, không khoảng trắng.
- `<source-slug>` là tên tài liệu BA gốc hoặc tên dự án/phase.
- File này là bản đồ từ tài liệu BA gốc sang các BA docs nhỏ đã tách.
- Không đặt tên chung như `index.md`, `split.md`, `ba-index.md` nếu không có source slug.

---

# BA Split Index: <Source / Project / Phase>

## Metadata

- **File:** `docs/ba/<source-slug>-split-index.md`
- **Ngày tạo:** `YYYY-MM-DD`
- **Ngày cập nhật:** `YYYY-MM-DD`
- **Status:** `<Draft / Active / Need Review / Deprecated>`
- **Source document:** `<path/link/tên tài liệu BA gốc>`
- **Source owner:** `<BA/team hoặc N/A>`
- **Split by:** `<agent/user>`
- **Review required:** `<Có/Không>`

## 1. Source Summary

- **Tài liệu BA gốc nói về:** `<summary>`
- **Phạm vi tổng:** `<scope>`
- **Các module/domain lớn:** `<module/domain list>`
- **Các actor chính:** `<actor list>`
- **Ghi chú quan trọng:** `<note hoặc N/A>`

## 2. Split Strategy

AIAgent phải tách tài liệu BA lớn theo đơn vị nhỏ nhất có thể plan/implement/test độc lập.

Ưu tiên tách theo thứ tự:

1. Module/domain khác nhau.
2. Feature/use case khác nhau trong cùng module.
3. Action/task khác nhau nếu có rule/logic/test riêng, ví dụ `create-product`, `update-product`, `delete-product`.
4. Business rule/calc/state transition riêng nếu đủ phức tạp để verify riêng.

Không tách máy móc nếu phần đó quá nhỏ và không có verify riêng.

## 3. Split Output Map

| BA doc nhỏ | Module/domain | Feature/action | Rule liên quan | Source section/page | Status |
|---|---|---|---|---|---|
| `docs/ba/<module>/<feature>-ba.md` | `<module>` | `<feature/action>` | `<BR IDs>` | `<section/page>` | `<Created/Updated/Need review>` |

## 4. Cross-Cutting Rules

Các rule dùng chung nhiều BA docs nhỏ. Khi tách, mỗi BA doc nhỏ phải reference lại rule chung này hoặc copy rule cần thiết nếu rule là bắt buộc để implement đúng.

| Rule ID | Rule | Áp dụng cho BA docs | Ghi chú |
|---|---|---|---|
| `BR-GLOBAL-001` | `<rule>` | `<file list>` | `<note>` |

## 5. Dependencies Between BA Docs

| BA doc | Phụ thuộc | Lý do | Có thể implement độc lập không |
|---|---|---|---|
| `<BA file>` | `<BA file hoặc N/A>` | `<reason>` | `<Có/Không/Điều kiện>` |

## 6. Unclear / Need BA Confirmation

| Câu hỏi | Source section | Ảnh hưởng | BA/user cần trả lời |
|---|---|---|---|
| `<question hoặc N/A>` | `<section/page>` | `<impact>` | `<answer needed>` |

## 7. Coverage Checklist

| Source section/page | Đã tách vào file nào | Đã đủ rule/AC chưa | Ghi chú |
|---|---|---|---|
| `<section/page>` | `<BA doc nhỏ>` | `<Có/Không>` | `<note>` |

## 8. Checklist Trước Khi Lưu

- [ ] Tên file đúng `docs/ba/<source-slug>-split-index.md`.
- [ ] Mỗi BA doc nhỏ có module/domain và feature/action rõ.
- [ ] Không nhét nhiều CRUD/module độc lập vào một BA doc lớn.
- [ ] Rule liên quan được gắn vào đúng BA doc nhỏ.
- [ ] Cross-cutting rules được ghi rõ và reference đúng.
- [ ] Cross-cutting rule chưa được BA confirm → ghi risk file tại `docs/risks/<PROJECT_KEY>/<artifact-group-slug>-risk.md` và liên kết lại trong split index metadata.
- [ ] Dependency giữa BA docs được ghi rõ.
- [ ] Open questions/need confirmation được ghi rõ.
- [ ] Có coverage map từ source section/page sang file BA nhỏ.
