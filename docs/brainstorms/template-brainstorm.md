# Brainstorm Template

> Copy file này khi tạo brainstorm mới. Không sửa trực tiếp template trừ khi muốn đổi chuẩn cho toàn bộ AIAgent.

## File Naming

Mọi artifact liên quan cùng một chức năng phải dùng chung `artifact-group-slug` ở đầu tên file. Xem `docs/ARTIFACT_NAMING.md`.

```text
docs/brainstorms/<PROJECT_KEY>/<artifact-group-slug>-brainstorm.md
```

Ví dụ: `docs/brainstorms/<project-scope>/media-owner-create-brainstorm.md`.

---

# Brainstorm: <Tên Task/Feature>

## Metadata

- **File:** `docs/brainstorms/<PROJECT_KEY>/<artifact-group-slug>-brainstorm.md`
- **Project key:** `<PROJECT_KEY>`
- **Artifact group slug:** `<artifact-group-slug>`
- **Ngày tạo:** `YYYY-MM-DD`
- **Ngày cập nhật:** `YYYY-MM-DD`
- **Status:** `<Draft / Ready for Plan / Need Clarification / Blocked>`
- **Scope:** `<repo/module/feature/TASK-ID>`
- **User request:** `<tóm tắt câu user yêu cầu>`
- **Next artifact dự kiến:** `<docs/requirements/... / docs/plans/... / implement trực tiếp / N/A>`

## 1. Requirement Summary

- **User muốn gì:** `<mô tả bằng ngôn ngữ của agent>`
- **Business goal:** `<mục tiêu nghiệp vụ hoặc N/A>`
- **Technical goal:** `<mục tiêu kỹ thuật>`
- **Expected outcome:** `<kết quả mong đợi>`
- **Non-goals / out of scope:** `<ngoài phạm vi hoặc N/A>`

## 2. Rule / Convention Đã Nạp

| Nguồn | Nội dung áp dụng | Ghi chú/conflict |
|---|---|---|
| `<AGENTS/CODEX/FLOW/WORKFLOW/skill/doc path>` | `<rule/convention>` | `<N/A hoặc conflict>` |

## 3. Rule Conflict / Assumption

| Loại | Nội dung | Ảnh hưởng | Cần user xác nhận |
|---|---|---|---|
| `<Conflict/Assumption/Open question/N/A>` | `<mô tả>` | `<impact>` | `<Có/Không>` |

## 4. Scope And Impact

| Khu vực | Có ảnh hưởng | Chi tiết | Mức độ |
|---|---|---|---|
| Module/service/class | `<Có/Không/Chưa rõ>` | `<chi tiết>` | `<Low/Medium/High>` |
| Database/schema/migration | `<Có/Không/Chưa rõ>` | `<chi tiết>` | `<Low/Medium/High>` |
| API/consumer/contract | `<Có/Không/Chưa rõ>` | `<chi tiết>` | `<Low/Medium/High>` |
| Event/message/cache | `<Có/Không/Chưa rõ>` | `<chi tiết>` | `<Low/Medium/High>` |
| Background job/schedule | `<Có/Không/Chưa rõ>` | `<chi tiết>` | `<Low/Medium/High>` |
| Permission/security/audit | `<Có/Không/Chưa rõ>` | `<chi tiết>` | `<Low/Medium/High>` |
| Performance/query/projection | `<Có/Không/Chưa rõ>` | `<chi tiết>` | `<Low/Medium/High>` |
| Test/manual verification | `<Có/Không/Chưa rõ>` | `<chi tiết>` | `<Low/Medium/High>` |

## 5. Existing Patterns / Code Reuse

| Pattern/code hiện có | Path | Có thể reuse/extend thế nào | Ghi chú |
|---|---|---|---|
| `<module/service/base/helper/mapper/validator>` | `<path>` | `<reuse/extend/reference>` | `<ghi chú>` |

## 6. Convention Notes

- **Folder/module:** `<convention>`
- **Naming/namespace:** `<convention>`
- **Request/response/error:** `<convention>`
- **Validation:** `<convention>`
- **Mapping/projection:** `<AutoMapper ProjectTo / Select / mapper khác / N/A>`
- **Repository/query/transaction:** `<convention>`
- **Async/CancellationToken:** `<convention>`
- **Logging/exception:** `<convention>`

## 7. Design Options

| Option | Mô tả | Ưu điểm | Nhược điểm/risk | Khi chọn |
|---|---|---|---|---|
| `Option A` | `<mô tả>` | `<pros>` | `<cons>` | `<condition>` |
| `Option B` | `<mô tả hoặc N/A>` | `<pros>` | `<cons>` | `<condition>` |

## 8. Recommended Design

- **Phương án chọn:** `<Option>`
- **Lý do chọn:** `<rationale>`
- **Trade-off chấp nhận:** `<trade-off>`
- **Pattern phải tuân thủ:** `<pattern/convention>`
- **Không chắc chắn / cần xác nhận:** `<N/A hoặc chi tiết>`

## 9. Task Breakdown Recommendation

| Phase/Task | Mục tiêu | File/area dự kiến | Verify riêng | Ghi chú |
|---|---|---|---|---|
| `Task 1` | `<goal>` | `<files/areas>` | `<build/unit/manual>` | `<notes>` |
| `Task 2` | `<goal hoặc N/A>` | `<files/areas>` | `<build/unit/manual>` | `<notes>` |

## 10. Test And Verification Strategy

- **Unit test nên có:** `<business rule/service policy/query/projection hoặc N/A>`
- **Manual test nên có:** `<API/runtime/integration hoặc N/A>`
- **Test data/seed/mock/stub:** `<chi tiết hoặc N/A>`
- **Build/test command dự kiến:** `<command hoặc TBD>`
- **Verify migration nếu có:** `<N/A hoặc chi tiết>`

## 11. Risks / Open Questions

| Risk/question | Mức độ | Ảnh hưởng | Đề xuất xử lý | Owner/decision |
|---|---|---|---|---|
| `<risk/question hoặc N/A>` | `<Low/Medium/High>` | `<impact>` | `<mitigation>` | `<user/agent/team>` |

## 12. Recommended Next Step

- **Next step:** `<ask-user / write-requirement / write-plan / implement / blocked>`
- **Skill tiếp theo nên dùng:** `<flow-requirements-output / flow-plan-output / ops-solution-design / implement-agent / N/A>`
- **User confirmation required:** `<Có/Không>`
- **Lý do:** `<ngắn gọn>`

## 13. Checklist Trước Khi Lưu

- [ ] Tên file đúng `docs/brainstorms/<PROJECT_KEY>/<artifact-group-slug>-brainstorm.md`.
- [ ] Không ghi đè `docs/brainstorms/template-brainstorm.md`.
- [ ] Dùng cùng `artifact-group-slug` với BA/requirement/plan/test/report liên quan.
- [ ] Có requirement summary, rule/convention, impact, reuse, design, task breakdown, test strategy, flow-risk và next step.
