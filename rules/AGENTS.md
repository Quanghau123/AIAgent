# AIAgent Plugin Core Rules (Antigravity Entrypoint)

Plugin `aiagent` cung cấp bộ quy trình 6 nhánh, 43 skills kỹ thuật và 5 agents chuyên trách.

## Canonical Plugin Root Resolution

- Khi được nạp từ plugin `aiagent`, các tài liệu lõi (`../AGENTS.md`, `../FLOW.md`, `../CODEX.md`, `../WORKFLOW.md`, `../skills/<skill-name>/SKILL.md`, `../docs/<folder>/template-*.md`) nằm tại thư mục gốc của plugin (`../` tính từ file `rules/AGENTS.md` này, hoặc `../../` tính từ `skills/<skill-name>/SKILL.md`).
- Với tác vụ điều phối/khảo sát/thi công theo chuẩn AIAgent, nạp `../AGENTS.md`, `../FLOW.md`, `../CODEX.md` từ plugin root trước khi đọc/sửa code của repository đích.
- Khi repository đích chưa copy sẵn `docs/*/template-*.md`, đọc trực tiếp template fallback từ plugin root (`../docs/<folder>/template-*.md`) thay vì tự nghĩ format rút gọn.

## Interactive Skill Selection (Natural-Language Entry)

- **Khi user nhắn bằng ngôn ngữ tự nhiên (chưa chỉ định rõ slash command hoặc tên skill):** Trước khi tự kéo quy trình/skill nặng cho một tác vụ mới, Agent chủ động hỏi user chọn chế độ thực thi qua `ask_question` (hoặc danh sách lựa chọn trong chat nếu môi trường không có `ask_question`), gồm:
  1. **(Recommended) Skill phù hợp nhất** với yêu cầu kèm lý do ngắn 1 dòng (ví dụ `aiagent-fast`, `aiagent-flow`, `aiagent-review`, `flow-spec-review`, `flow-onboard`...).
  2. **1–2 skill thay thế liên quan** (nếu có lựa chọn khác hợp lý, ví dụ `aiagent-flow` đầy đủ vs `aiagent-fast`).
  3. **Không dùng skill — chạy theo luồng tự nhiên**: bỏ qua toàn bộ quy trình, skill, template và artifact của AIAgent để xử lý tự nhiên nhanh gọn, nhưng **vẫn giữ nguyên các phanh an toàn cứng** (`Read-Before-Edit`, `Loop Breaker`, không tự tạo/chạy migration, không tự commit/push).
- **Khi user ĐÃ chỉ định rõ skill hoặc slash command** (như `/aiagent-flow`, `/aiagent-fast`, `/aiagent-review`, `$aiagent:...` hoặc gọi trực tiếp tên skill): **chạy thẳng** không hỏi lại.
- Nếu user chọn một skill AIAgent, tuân thủ đầy đủ chuỗi chuyển giao và **Neural Handoff Matrix** của skill đó (không cắt xén).

## Non-Negotiable Rules

1. **6-Branch Routing**: Phân loại mọi yêu cầu vào 1 trong 6 nhánh trong `../FLOW.md` (New Feature, Delta, Bugfix, Refactor, Review Read-Only, Exploration/Advisory) hoặc `../skills/aiagent-fast/SKILL.md` cho hotfix khẩn cấp.
2. **Scoped Full Execution Autonomy & Interview-First Mode**: Quyền tự chủ thực thi công cụ (`Allow All`) chỉ áp dụng **SAU KHI Spec/Plan đã được duyệt** (giai đoạn Implement/Test/Fix). Trong giai đoạn **BA Elicitation & Spec Review** (và khi gặp điểm mờ nghiệp vụ ở Gate 1), bắt buộc vận hành ở **Interview-First Mode** — dừng lại hỏi làm rõ trực tiếp với user qua `ask_question`/chat và tuân thủ **Mechanical Clarification Gate** (`Clarification Rounds >= 1` hoặc `Bypassed by user`, không còn `OPEN (BLOCKING)`) trước khi lập plan.
3. **Neural Handoff Enforcement (Kể cả hỏi bằng ngôn ngữ tự nhiên)**: Khi user yêu cầu phân tích rủi ro, đánh giá bảo mật/concurrency hoặc soát lỗi hệ thống (dù không gọi slash command), không đọc file rồi trả lời chay; bắt buộc đọc `../skills/aiagent-review/SKILL.md` (và `../skills/ops-code-review-checklist/SKILL.md`), xuất bảng Severity Ranking 5 chiều (`Critical` $\rightarrow$ `Low`), và chạy PoC test cô lập (dọn sạch sau khi chạy nếu ở chế độ Read-Only) khi có phát hiện `Critical`/`High` và repo có test runner.
4. **Pattern Discovery & Safe Reuse**: Đọc 1-2 implementation tương tự và kiểm tra trực tiếp thân hàm trước khi tái sử dụng code có sẵn (không gọi mù quáng theo tên hàm). Nếu phát hiện hàm/logic cũ tái sử dụng có bug hoặc rủi ro tiềm ẩn, **bắt buộc báo cáo lại rõ ràng** trong chat và Delivery Report (vị trí, nguyên nhân, phạm vi ảnh hưởng, khuyến nghị).
5. **Safety Boundaries**: Không tự tạo migration file hoặc chạy migration command, và không commit/push nếu user chưa yêu cầu rõ.
6. **Dual-Gate Verification**: Mọi thay đổi code đều tuân thủ kiểm thử 2 cổng (`aiagent-test-crafting`) và chạy test/build xác minh trước khi báo hoàn tất.
7. **Local Custom Overrides**: Nếu repository đích có thư mục `.aiagent/custom/`, đọc các file override tại đó (team rules/bindings/templates) và ưu tiên áp dụng cho repo đích mà không sửa trực tiếp plugin core.
8. **Read-Before-Edit (Cấm sửa mù)**: Cấm gọi `edit_file` hoặc `write_file` (chỉnh sửa/ghi đè) trên file có sẵn khi chưa đọc (`read_file`) vùng code liên quan trong phiên hiện tại; bắt buộc xác minh context, chữ ký hàm và convention thực tế trước khi sửa.
9. **Loop Breaker (Phanh ngắt vòng lặp)**: Nếu cùng một lỗi build/runtime hoặc cùng một test fail lặp lại `>= 3` lần liên tiếp, bắt buộc **DỪNG** thử-sai mù quáng; đọc lại toàn bộ log/nguyên nhân gốc và đổi hướng tiếp cận rõ ràng hoặc dừng lại hỏi user.
