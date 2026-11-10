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

- **Quyền hạn thực thi tối đa (Full Execution Autonomy)**: Mọi thao tác công cụ (đọc, ghi, sửa file, thực thi bash/powershell, build, test, grep, search) đều được cấp quyền tự động thực hiện (`Allow All`), tuyệt đối KHÔNG dừng lại hỏi xin quyền thao tác công cụ. CHỈ dừng lại hỏi người dùng khi gặp vấn đề nghiệp vụ mơ hồ hoặc các quyết định kiến trúc/nghiệp vụ thật sự cần xác nhận.
- Không code task không-trivial khi chưa nạp rule/convention, hiểu requirement, phân tích impact và tìm pattern/code có sẵn.
- Không quét toàn bộ `docs` hoặc `skills` mặc định; tìm theo TASK-ID, module, feature slug, endpoint, artifact hoặc artifact-group-slug.
- Không tự tạo migration file và không tự chạy migration command nếu user chưa yêu cầu rõ.
- Logic nghiệp vụ mới cần unit test focused khi repo có test pattern phù hợp.
- Không gom nhiều bounded context vào module tổng kiểu `Common`, `SharedFeature`, `Integration`, `Sync` nếu lifecycle khác nhau.
- Không chuyển phase nếu behavior thay đổi nhưng chưa cập nhật `docs/new_flows`, `docs/Test`, `docs/report`.
- Không báo Done nếu chưa self review quality/performance/security hoặc chưa nêu blocker verify rõ ràng.
- Không commit/push nếu user chưa yêu cầu.
