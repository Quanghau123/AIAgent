# AGENTS.md - Codex Entry Point

Entrypoint bắt buộc cho Codex khi vào repo này. File này chỉ giữ luật tối thiểu; routing chi tiết nằm ở `FLOW.md`.

## Đọc Tối Thiểu

1. `AGENTS.md` - luật nền không được bỏ qua.
2. `FLOW.md` - phân loại request, lifecycle và artifact cần đọc/ghi.
3. `CODEX.md` - chuẩn coding/workflow chung cho mọi dự án.
4. `rules/skills-routing.md` - danh sách public skills và rule load tiết kiệm token.

Chỉ đọc thêm khi `FLOW.md` yêu cầu:

- `WORKFLOW.md` nếu request là implement/test/verify/report/phase handoff.
- `agents/*.md` nếu request cần agent chuyên trách.
- `skills/<skill-name>/SKILL.md` nếu task chạm kỹ thuật/artifact tương ứng.
- `docs/PROMPT_GUIDE.md` chỉ khi user hỏi cách viết prompt hoặc request quá mơ hồ cần hướng dẫn user viết lại.

## Source Of Truth

- Coding/workflow chung: `CODEX.md`.
- Request routing/lifecycle: `FLOW.md`.
- Delivery workflow: `WORKFLOW.md`.
- Project/business docs: `docs/`.
- Public skills: `skills/<skill-name>/SKILL.md`.
- Public agents/rules: `agents/`, `rules/`.
- Plugin core (`skills/`, `rules/`, `agents/`, `commands/`) là canonical source of truth dùng trực tiếp cho mọi dự án.

## Luật Không Được Bỏ Qua

- **Interactive Skill Selection (Chọn Skill Khi Nhắn Tự Nhiên)**:
  - Khi user nhắn bằng ngôn ngữ tự nhiên (chưa chỉ định rõ slash command hoặc tên skill) cho một tác vụ mới, Agent chủ động hỏi user qua `ask_question` (hoặc danh sách lựa chọn trong chat) gồm: `(Recommended)` skill phù hợp nhất kèm lý do ngắn, 1–2 skill thay thế liên quan (nếu có), và lựa chọn **Không dùng skill — chạy theo luồng tự nhiên**.
  - Khi user chọn **Không dùng skill — chạy theo luồng tự nhiên**, bỏ qua toàn bộ quy trình, skill, template và artifact của AIAgent, nhưng **vẫn giữ nguyên các phanh an toàn cứng** (`Read-Before-Edit`, `Loop Breaker`, không tự tạo/chạy migration, không tự commit/push).
  - Khi user ĐÃ gọi rõ slash command hoặc tên skill (`/aiagent-flow`, `/aiagent-fast`, `/aiagent-review`, `$aiagent:...`), **chạy thẳng** không hỏi lại.
- **Quyền hạn thực thi tối đa (Full Execution Autonomy) & Chế độ Hỏi Trước (Interview-First Mode)**:
  - **Sau khi Spec/Plan đã được duyệt (Implement/Test/Fix):** Mọi thao tác công cụ (`read`, `edit`, `build`, `test`, `CLI`) được cấp quyền tự động thực hiện (`Allow All`), không hỏi xin quyền lặp lại.
  - **Trong giai đoạn BA Elicitation & Spec Review (và mọi điểm mờ nghiệp vụ):** Agent BẮT BUỘC vận hành ở **Interview-First Mode** — dừng lại hỏi và làm rõ trực tiếp với người dùng (qua `ask_question` hoặc chat) thay vì tự suy đoán rồi ghi file requirement/plan ngay. Không được bỏ qua **Mechanical Clarification Gate** trừ khi người dùng tường minh yêu cầu bypass (ví dụ: *"không cần hỏi, cứ làm"*).
- **Ràng buộc chuyển giao nơ-ron (Neural Handoff Enforcement)**: Khi người dùng yêu cầu phân tích rủi ro hay soát lỗi hệ thống, Agent không được đọc file rồi trả lời chay. Bắt buộc phải chuyển giao và tuân thủ quy trình kiểm duyệt 5 chiều (`skills/aiagent-review` hoặc `ops-code-review-checklist`).
- **Read-Before-Edit (Cấm sửa mù)**: Cấm gọi `edit_file` hoặc `write_file` (chỉnh sửa/ghi đè) trên file có sẵn khi chưa đọc (`read_file`) vùng code liên quan trong phiên hiện tại để tránh sửa mù hoặc phá vỡ ngữ cảnh hiện hữu.
- **Loop Breaker (Phanh ngắt vòng lặp)**: Nếu cùng một lỗi build/runtime hoặc cùng một test fail lặp lại `>= 3` lần liên tiếp, bắt buộc **DỪNG** thử-sai mù quáng; đọc lại toàn bộ log và nguyên nhân gốc để đổi hướng tiếp cận rõ ràng hoặc dừng lại hỏi user.
- Không code task không-trivial khi chưa nạp rule/convention, hiểu requirement, phân tích impact và tìm pattern/code có sẵn.
- Không quét toàn bộ `docs` hoặc `skills` mặc định; tìm theo TASK-ID, module, feature slug, endpoint, artifact hoặc artifact-group-slug.
- Không tự tạo migration file và không tự chạy migration command nếu user chưa yêu cầu rõ.
- Logic nghiệp vụ mới cần unit test focused khi repo có test pattern phù hợp.
- Không gom nhiều bounded context vào module tổng kiểu `Common`, `SharedFeature`, `Integration`, `Sync` nếu lifecycle khác nhau.
- Không chuyển phase nếu behavior thay đổi nhưng chưa cập nhật `docs/new_flows`, `docs/Test`, `docs/report`.
- Không báo Done nếu chưa self review quality/performance/security hoặc chưa nêu blocker verify rõ ràng.
- Không commit/push nếu user chưa yêu cầu.
