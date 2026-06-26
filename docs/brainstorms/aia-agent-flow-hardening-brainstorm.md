# Brainstorm: AIAgent Flow Hardening

## Metadata

- **File:** docs/brainstorms/aia-agent-flow-hardening-brainstorm.md
- **Artifact group slug:** ia-agent-flow-hardening
- **Ngày tạo:** $date
- **Ngày cập nhật:** $date
- **Status:** Ready for Plan
- **Scope:** AIAgent routing/workflow/skills/prompts
- **User request:** Giả lập ví dụ để kiếm lỗ hổng trong bộ AIAgent và khắc phục để agent làm việc đúng flow khi user truyền yêu cầu.
- **Next artifact dự kiến:** Cập nhật FLOW.md, WORKFLOW.md, runtime skills/prompts và templates liên quan

## 1. Requirement Summary

- **User muốn gì:** Kiểm thử bằng các tình huống giả lập, phát hiện điểm flow chưa khóa chặt và vá để AIAgent tự định tuyến đúng.
- **Business goal:** Giảm rối khi agent đọc docs, giảm token, tránh nhảy thẳng vào code khi chưa đủ context.
- **Technical goal:** Chuẩn hóa gates đầu vào/đầu ra giữa BA, brainstorm, requirement, risk, old flow, plan, implement, test, new flow, report.
- **Expected outcome:** Khi user đưa yêu cầu mới, agent biết khi nào phải split BA, khi nào hỏi lại, khi nào được plan/code, và artifact nào phải đọc/ghi.
- **Non-goals / out of scope:** Không sửa business app code; không tạo migration; không thay đổi toolchain ngoài repo AIAgent.

## 2. Rule / Convention Đã Nạp

| Nguồn | Nội dung áp dụng | Ghi chú/conflict |
|---|---|---|
| AGENTS.md | Entry point tối thiểu, không đọc tràn lan | N/A |
| FLOW.md | Router theo request type và artifact | Cần thêm gates rõ hơn |
| WORKFLOW.md | Pipeline delivery và task breakdown | Cần thêm stage contract |
| docs/ARTIFACT_NAMING.md | rtifact-group-slug cùng prefix | Đã xử lý chống trùng UC/source |
| .codex/skills/task-brainstorm/SKILL.md | Discovery trước non-trivial task | Cần thêm classification và transition |
| .codex/skills/task-writing-plan/SKILL.md | Plan sau requirement/brainstorm | Cần bắt buộc dùng plan template và pre-implementation gate |

## 3. Rule Conflict / Assumption

| Loại | Nội dung | Ảnh hưởng | Cần user xác nhận |
|---|---|---|---|
| Assumption | Task đơn giản có thể làm trực tiếp nhưng vẫn phải self-check/output ngắn | Tránh over-document | Không |
| Open question | Nếu nhiều artifact cùng prefix nhưng khác UC, agent nên hỏi user | Tránh đọc nhầm nghiệp vụ | Có khi ambiguity không tự phân giải được |
| Assumption | Non-trivial code task cần user confirm plan trước code | Giảm code sai scope | Không, trừ khi user yêu cầu emergency/direct fix |

## 4. Scope And Impact

| Khu vực | Có ảnh hưởng | Chi tiết | Mức độ |
|---|---|---|---|
| Routing docs | Có | FLOW.md, WORKFLOW.md | High |
| Runtime prompts | Có | .codex/skills/*, .codex/prompts/* | High |
| Templates | Có | docs/plans/template-feature-plan.md | Medium |
| Code app | Không | Không chạm app code | Low |
| Test/manual verification | Có | Rà scan placeholder/corruption | Medium |

## 5. Existing Patterns / Code Reuse

| Pattern/code hiện có | Path | Có thể reuse/extend thế nào | Ghi chú |
|---|---|---|---|
| Artifact naming | docs/ARTIFACT_NAMING.md | Dùng làm source cho slug/gating | N/A |
| Brainstorm template | docs/brainstorms/template-brainstorm.md | Ghi audit artifact này | N/A |
| Plan template | docs/plans/template-feature-plan.md | Thêm stage contract/pre-code gate | N/A |
| Runtime skills | .codex/skills/task-brainstorm, .codex/skills/task-writing-plan | Đồng bộ prompt runtime | Cần mirror sang .codex/prompts |

## 6. Convention Notes

- **Folder/module:** Không thêm root doc dư nếu có thể tích hợp vào file hiện có.
- **Naming/namespace:** Dùng ia-agent-flow-hardening cho artifact audit.
- **Request/response/error:** Khi thiếu context hoặc nhiều candidate, hỏi user thay vì suy đoán.
- **Validation:** Trước khi chuyển stage, kiểm tra input/output artifact của stage trước.
- **Mapping/projection:** N/A.
- **Repository/query/transaction:** N/A.
- **Async/CancellationToken:** N/A.
- **Logging/exception:** N/A.

## 7. Design Options

| Option | Mô tả | Ưu điểm | Nhược điểm/risk | Khi chọn |
|---|---|---|---|---|
| Option A | Thêm file workflow mới riêng | Rõ | Tăng file cần đọc | Không chọn |
| Option B | Vá trực tiếp FLOW.md, WORKFLOW.md, skills/prompts | Ít file, entrypoint hiện có mạnh hơn | Cần kiểm tra đồng bộ | Chọn |

## 8. Recommended Design

- **Phương án chọn:** Option B.
- **Lý do chọn:** Giữ bộ AIAgent gọn, giảm token, tránh thêm entrypoint mới.
- **Trade-off chấp nhận:** Các file chính dài hơn một chút nhưng flow rõ hơn.
- **Pattern phải tuân thủ:** rtifact-group-slug, stage gate, không đọc tràn lan.
- **Không chắc chắn / cần xác nhận:** N/A.

## 9. Task Breakdown Recommendation

| Phase/Task | Mục tiêu | File/area dự kiến | Verify riêng | Ghi chú |
|---|---|---|---|---|
| Task 1 | Thêm simulated scenarios/gates | FLOW.md, WORKFLOW.md | Scan heading/keyword | Bắt rõ simple vs non-trivial |
| Task 2 | Đồng bộ runtime skills/prompts | .codex/skills/*, .codex/prompts/* | Scan consistency | Tránh Codex runtime bỏ qua template |
| Task 3 | Cập nhật plan template | docs/plans/template-feature-plan.md | Scan artifact naming | Bắt input/output của stage |

## 10. Test And Verification Strategy

- **Unit test nên có:** N/A.
- **Manual test nên có:** Đọc flow với 5 case giả lập: BA lớn, implement non-trivial, bug nhỏ, ambiguity slug, post-code delivery.
- **Test data/seed/mock/stub:** N/A.
- **Build/test command dự kiến:** g scan placeholder/corruption/old naming.
- **Verify migration nếu có:** N/A.

## 11. Risks / Open Questions

| Risk/question | Mức độ | Ảnh hưởng | Đề xuất xử lý | Owner/decision |
|---|---|---|---|---|
| Agent code luôn dù chưa có plan | High | Sai scope, khó review | Thêm pre-code gate trong workflow/skill | Agent |
| Agent tạo artifact thiếu prefix khi có BA thứ 2 | Medium | Đọc nhầm file | Đã có suffix UC/source; nhắc lại trong gates | Agent |
| Task nhỏ bị ép quy trình quá nặng | Medium | Tốn token | Thêm direct-fix lane | Agent |
| Plan không dùng template | Medium | Output thiếu data cho implement | Bắt đọc/copy plan template | Agent |

## 12. Recommended Next Step

- **Next step:** write-plan / patch workflow
- **Skill tiếp theo nên dùng:** 	ask-writing-plan
- **User confirmation required:** Không
- **Lý do:** User đã yêu cầu khắc phục tốt nhất các lỗ hổng.

## 13. Checklist Trước Khi Lưu

- [x] Tên file đúng docs/brainstorms/<artifact-group-slug>-brainstorm.md.
- [x] Không ghi đè docs/brainstorms/template-brainstorm.md.
- [x] Dùng cùng rtifact-group-slug với các artifact liên quan.
- [x] Có requirement summary, rule/convention, impact, reuse, design, task breakdown, test strategy, risk và next step.
