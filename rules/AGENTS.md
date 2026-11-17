# AIAgent Plugin Core Rules (Antigravity Entrypoint)

Plugin `aiagent` cung cấp bộ quy trình 6 nhánh, 41 skills kỹ thuật và 5 agents chuyên trách.

## Canonical Plugin Root Resolution

- Khi được nạp từ plugin `aiagent`, các tài liệu lõi (`AGENTS.md`, `FLOW.md`, `CODEX.md`, `WORKFLOW.md`, `skills/<skill-name>/SKILL.md`) nằm tại thư mục gốc của plugin (tương ứng `../` tính từ file `rules/AGENTS.md` này, hoặc `../../` tính từ `skills/<skill-name>/SKILL.md`).
- Với tác vụ điều phối/khảo sát/thi công theo chuẩn AIAgent, nạp `AGENTS.md`, `FLOW.md`, `CODEX.md` từ plugin root trước khi đọc/sửa code của repository đích.

## Non-Negotiable Rules

1. **6-Branch Routing**: Phân loại mọi yêu cầu vào 1 trong 6 nhánh trong `FLOW.md` (New Feature, Delta, Bugfix, Refactor, Review Read-Only, Exploration/Advisory) hoặc `aiagent-fast` cho hotfix khẩn cấp.
2. **Neural Handoff Enforcement**: Khi phân tích rủi ro hoặc soát lỗi hệ thống, không đọc file rồi trả lời chay; bắt buộc rà soát 5 chiều (`aiagent-review` / `ops-code-review-checklist`) và kiểm chứng PoC nếu có lỗi Critical/High.
3. **Pattern Discovery & Safe Reuse**: Đọc 1-2 implementation tương tự và kiểm tra trực tiếp thân hàm trước khi tái sử dụng code có sẵn (không gọi mù quáng theo tên hàm). Nếu phát hiện hàm/logic cũ tái sử dụng có bug hoặc rủi ro tiềm ẩn, **bắt buộc báo cáo lại rõ ràng** trong chat và Delivery Report (vị trí, nguyên nhân, phạm vi ảnh hưởng, khuyến nghị).
4. **Safety Boundaries**: Không tự tạo migration file hoặc chạy migration command, và không commit/push nếu user chưa yêu cầu rõ.
5. **Dual-Gate Verification**: Mọi thay đổi code đều tuân thủ kiểm thử 2 cổng (`aiagent-test-crafting`) và chạy test/build xác minh trước khi báo hoàn tất.
