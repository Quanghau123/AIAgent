# AIAgent Plugin Core Rules (Antigravity Entrypoint)

Plugin `aiagent` cung cấp bộ quy trình 6 nhánh, 43 skills kỹ thuật và 5 agents chuyên trách.

## Canonical Plugin Root Resolution

- Khi được nạp từ plugin `aiagent`, các tài liệu lõi (`../AGENTS.md`, `../FLOW.md`, `../CODEX.md`, `../WORKFLOW.md`, `../skills/<skill-name>/SKILL.md`, `../docs/<folder>/template-*.md`) nằm tại thư mục gốc của plugin (`../` tính từ file `rules/AGENTS.md` này, hoặc `../../` tính từ `skills/<skill-name>/SKILL.md`).
- Với tác vụ điều phối/khảo sát/thi công theo chuẩn AIAgent, nạp `../AGENTS.md`, `../FLOW.md`, `../CODEX.md` từ plugin root trước khi đọc/sửa code của repository đích.
- Khi repository đích chưa copy sẵn `docs/*/template-*.md`, đọc trực tiếp template fallback từ plugin root (`../docs/<folder>/template-*.md`) thay vì tự nghĩ format rút gọn.

## Non-Negotiable Rules

1. **6-Branch Routing**: Phân loại mọi yêu cầu vào 1 trong 6 nhánh trong `../FLOW.md` (New Feature, Delta, Bugfix, Refactor, Review Read-Only, Exploration/Advisory) hoặc `../skills/aiagent-fast/SKILL.md` cho hotfix khẩn cấp.
2. **Neural Handoff Enforcement (Kể cả hỏi bằng ngôn ngữ tự nhiên)**: Khi user yêu cầu phân tích rủi ro, đánh giá bảo mật/concurrency hoặc soát lỗi hệ thống (dù không gọi slash command), không đọc file rồi trả lời chay; bắt buộc đọc `../skills/aiagent-review/SKILL.md` (và `../skills/ops-code-review-checklist/SKILL.md`), xuất bảng Severity Ranking 5 chiều (`Critical` $\rightarrow$ `Low`), và chạy PoC test cô lập (dọn sạch sau khi chạy nếu ở chế độ Read-Only) khi có phát hiện `Critical`/`High` và repo có test runner.
3. **Pattern Discovery & Safe Reuse**: Đọc 1-2 implementation tương tự và kiểm tra trực tiếp thân hàm trước khi tái sử dụng code có sẵn (không gọi mù quáng theo tên hàm). Nếu phát hiện hàm/logic cũ tái sử dụng có bug hoặc rủi ro tiềm ẩn, **bắt buộc báo cáo lại rõ ràng** trong chat và Delivery Report (vị trí, nguyên nhân, phạm vi ảnh hưởng, khuyến nghị).
4. **Safety Boundaries**: Không tự tạo migration file hoặc chạy migration command, và không commit/push nếu user chưa yêu cầu rõ.
5. **Dual-Gate Verification**: Mọi thay đổi code đều tuân thủ kiểm thử 2 cổng (`aiagent-test-crafting`) và chạy test/build xác minh trước khi báo hoàn tất.
6. **Local Custom Overrides**: Nếu repository đích có thư mục `.aiagent/custom/`, đọc các file override tại đó (team rules/bindings/templates) và ưu tiên áp dụng cho repo đích mà không sửa trực tiếp plugin core.
