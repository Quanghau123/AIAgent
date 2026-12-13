# QUICKSTART INTEGRATION - TÍCH HỢP AIAGENT TRONG 5 PHÚT

Tài liệu này hướng dẫn cách tích hợp plugin **AIAgent** vào dự án C# / .NET bất kỳ. Quá trình thiết lập diễn ra nhanh chóng chỉ với 1 lệnh cài đặt duy nhất.

---

## 1. Cài Đặt 1 Lệnh Duy Nhất (Single-Command Setup)

### Lựa chọn A: Cài đặt Toàn cục Ăn Toàn Bộ Dự Án (Global Level - Khuyên Dùng)
Cài đặt 1 lần duy nhất trên máy, mở bất kỳ thư mục dự án nào lên cũng tự động có sẵn:

- **Trên Claude Code**:
  ```bash
  claude plugin install aiagent --marketplace Quanghau123/AIAgent --scope user
  ```
  *(Hoặc gõ trong chat: `/plugin install aiagent --marketplace Quanghau123/AIAgent --scope user`)*

- **Trên Codex**:
  ```bash
  codex plugin marketplace add Quanghau123/AIAgent
  codex plugin add aiagent@aiagent
  ```
  *(Cài đặt trực tiếp vào hệ thống Codex trên máy, tự động kích hoạt cho mọi dự án).*

- **Trên Antigravity**:
  ```bash
  agy plugin install https://github.com/Quanghau123/AIAgent
  # Hoặc từ thư mục local đã stage (không kèm .git trên Windows):
  agy plugin install /path/to/AIAgent-staged
  ```
  *(Cài đặt plugin trực tiếp vào Antigravity; có thể bật/tắt tại **Customizations > Installed** hoặc kiểm tra với `agy plugin list`. Trên Windows, tránh chạy `agy plugin install .` trực tiếp trong thư mục đang có `.git` / worktrees vì `os.Rename` dễ gặp `Access is denied` — ưu tiên cài từ GitHub URL hoặc bản copy sạch không chứa `.git`).*

---

### Lựa chọn B: Cài đặt Riêng lẻ Cho Từng Dự Án (Project Level)

- **Dành cho Claude Code**:
  Mở terminal tại thư mục dự án C# của bạn và chạy:
  ```bash
  /plugin install aiagent --marketplace Quanghau123/AIAgent
  ```
  *(Hoặc dùng local: `claude --plugin-dir /path/to/AIAgent`)*

- **Dành cho Codex**:
  Thêm plugin vào `.agents/plugins/marketplace.json` của workspace:
  ```json
  {
    "name": "aiagent",
    "source": {
      "type": "git",
      "url": "https://github.com/Quanghau123/AIAgent.git"
    }
  }
  ```

- **Trên Antigravity**:
  Đặt plugin tại `.agents/plugins/aiagent/` trong workspace hoặc khai báo đường dẫn thư mục chứa plugin trong `.agents/plugins.json`:
  ```json
  {
    "entries": [
      { "path": "tools/plugins" }
    ]
  }
  ```

---

## 2. Nguyên Tắc Cấp Quyền, Tự Chủ Thực Thi & Interview-First Mode

Trong hệ sinh thái AIAgent:
- **Toàn quyền thực thi công cụ (SAU KHI duyệt Spec/Plan — Implement/Test/Fix)**: Cả Codex, Claude Code và Antigravity được tự chủ đọc, sửa, chạy CLI (`dotnet build`, `dotnet test`, `git`) mà không cần hỏi xin quyền công cụ.
- **Interview-First Mode (Trong giai đoạn BA Elicitation & Spec Review)**: Agent BẮT BUỘC dừng hỏi trực tiếp người dùng (qua `ask_question` hoặc chat) thay vì tự suy đoán. `ba-analyst` không ghi file requirement ở Turn 1 (trừ khi bạn nói rõ *"không cần hỏi, cứ làm"*), `flow-spec-review` đưa ngay câu hỏi `OPEN (BLOCKING)` lên chat, và **Mechanical Clarification Gate** chặn lên plan nếu `Clarification Rounds: 0` (không bypass) hoặc còn `Has OPEN (BLOCKING)`.
- **Cấu hình bypass popup xin quyền trên Claude Code**: Tạo file `.claude/settings.json` trong thư mục dự án với cấu hình cho phép tự động:

```json
{
  "permissions": {
    "defaultMode": "bypassPermissions"
  }
}
```
*(Hoặc dùng chế độ cấp phép tự do theo whitelist lệnh CLI thông dụng).*

---

## 3. Khai Báo Ranh Giới Dự Án (Project Binding - 3 Phút)

AIAgent là bộ kỹ năng di động (Portable). Để Agent viết code chuẩn 100% theo phong cách riêng của dự án bạn, hãy copy bảng dưới đây và dán vào prompt đầu tiên hoặc lưu vào file `.claude/project-binding.md` của dự án:

```markdown
### Project Binding Context
- **Base Controller**: `BaseApiController` (kế thừa ControllerBase)
- **Response Wrapper**: `ApiResponse<T>` / `SuccessResultWrapper<T>`
- **Error Middleware**: `CustomException` / `HttpCustomException`
- **ORM & Data Access**: `EF Core 8+` + `IUnitOfWork` + `IRepository<T>`
- **Validation**: `FluentValidation` (RuleFor + CascadeMode.Stop)
- **Mapping**: `AutoMapper` (dùng `ProjectTo<TResponse>` cho list query)
- **Message Provider**: `Messages<T>` hoặc `IStringLocalizer<T>`
- **Database Engine**: `PostgreSQL` (hoặc `SQL Server`)
```

---

## 4. Cách Sử Dụng: Claude Code (`/`) vs Codex (`$`) vs Antigravity (`/`)

Mỗi nền tảng có cơ chế gọi skill khác nhau:
- **Claude Code**: Dùng dấu `/` để mở menu lệnh và kỹ năng. Lệnh chuẩn là `/aiagent:<tên-lệnh>` (ví dụ: `/aiagent:aiagent-flow`), một số môi trường hỗ trợ dạng viết tắt `/aiagent-flow`.
- **Codex**: Dùng dấu `$` để mở menu skill (dấu `/` trên Codex dành riêng cho lệnh hệ thống client). Bạn cũng có thể yêu cầu bằng ngôn ngữ tự nhiên.
- **Antigravity**: Dùng dấu `/` để gọi skill (ví dụ: `/aiagent-flow`, `/aiagent-fast`, `/aiagent-review`) hoặc nhắc trực tiếp tên skill bằng ngôn ngữ tự nhiên. Các rules (`rules/AGENTS.md`, `rules/skills-routing.md`) và 5 subagents (`agents/*.md`) tự động được nạp khi plugin đang bật.

---

### Cách 1: Sử Dụng Lệnh Điều Phối Tự Động (Khuyên Dùng Hàng Ngày)
Bạn không cần nhớ từng kỹ năng lẻ, Agent sẽ tự động nạp đúng các skill cần thiết:

1. **Lập trình khẩn cấp (Fast-Track / Code Nhanh)**:
   - **Claude Code**: `/aiagent:aiagent-fast [yêu cầu]` *(hoặc `/aiagent-fast`)*
   - **Codex**: `$aiagent:aiagent-fast [yêu cầu]` *(hoặc gõ: `Code nhanh...`)*
   *Xử lý khẩn cấp các task gấp, hotfix production, micro-feature với zero-doc footprint, bỏ qua các tầng tài liệu trung gian cồng kềnh nhưng vẫn giữ trọn vẹn an toàn mã nguồn.*

2. **Phát triển tính năng / Sửa lỗi / Refactor (Toàn trình)**:
   - **Claude Code**: `/aiagent:aiagent-flow [yêu cầu]` *(hoặc `/aiagent-flow`)*
   - **Codex**: `$aiagent:aiagent-flow [yêu cầu]` *(hoặc gõ: `Dùng aiagent flow để...`)*
   *Agent sẽ tự động nhận diện 1 trong 6 nhánh, khảo sát kiến trúc, chia phase và tự nạp các skill như `code-ef-core`, `code-api-design`, `code-unit-test`.*

3. **Soát lỗi & Review chất lượng mã nguồn (5 chiều Read-Only)**:
   - **Claude Code**: `/aiagent:aiagent-review [phạm vi]` *(hoặc `/aiagent-review`)*
   - **Codex**: `$aiagent:aiagent-review [phạm vi]` *(hoặc gõ: `Chạy aiagent review trên diff hiện tại`)*
   *Agent sẽ quét toàn bộ git diff qua 5 chiều và xuất báo cáo xếp hạng Critical $\rightarrow$ Low.*

4. **Cấu hình & Tích hợp nhanh**:
   - **Claude Code**: `/aiagent:aiagent-setup` *(hoặc `/aiagent-setup`)*
   - **Codex**: `$aiagent:aiagent-setup`

5. **Thiết kế kiểm thử 2 cổng & Săn lỗi nghiệp vụ**:
   - **Claude Code**: `/aiagent:aiagent-test-crafting [yêu cầu]` *(hoặc `/aiagent-test-crafting`)*
   - **Codex**: `$aiagent:aiagent-test-crafting [yêu cầu]` *(hoặc gõ: `Thiết kế testcase...`)*
   *Rào trước kịch bản lỗi & làm rõ nghiệp vụ ở Gate 1 (Pre-Code), nghiệm thu hộp đen thực chứng ở Gate 2 (Pre-QC).*

---

### Cách 2: Gọi Trực Tiếp Từng Kỹ Năng Chuyên Sâu (Direct Skill Execution)
Khi cần xử lý ngay một tác vụ cụ thể mà không muốn chạy toàn bộ quy trình flow, bạn có thể gọi trực tiếp bất kỳ skill nào:

- **Trên Claude Code**: `/aiagent:<skill-name> [yêu cầu]`
- **Trên Codex**: `$aiagent:<skill-name> [yêu cầu]` *(hoặc nhắc tên skill trong prompt)*

Ví dụ:
- `$aiagent:code-ef-core` / `/aiagent:code-ef-core`: Tối ưu truy vấn EF Core, cấu hình Fluent API.
- `$aiagent:code-concurrency-patterns` / `/aiagent:code-concurrency-patterns`: Xử lý tranh chấp cao bằng SQL CAS.
- `$aiagent:infra-redis` / `/aiagent:infra-redis`: Cấu hình Redis key, TTL hoặc Distributed Lock tinh gọn ($< 500ms$).
- `$aiagent:code-validations` / `/aiagent:code-validations`: Viết bộ validator FluentValidation chuẩn `CascadeMode.Stop`.
- `$aiagent:code-unit-test` / `/aiagent:code-unit-test`: Viết 3-5 unit tests focused cho logic nghiệp vụ.
- `$aiagent:aiagent-test-crafting` / `/aiagent:aiagent-test-crafting`: Thiết kế testcase 2 cổng, phân tích blast radius và săn lỗi nghiệp vụ.

*(Xem danh mục và công dụng chi tiết của toàn bộ 43 kỹ năng tại [README.md - Mục 5.3](../README.md#53-b%E1%BA%A3ng-tra-c%E1%BB%A9u-to%C3%A0n-b%E1%BB%99-43-k%E1%BB%B9-n%C4%83ng-k%E1%BB%B9-thu%E1%BA%ADt-full-skills-catalog) hoặc `rules/skills-routing.md`).*

---

## 5. Hướng Dẫn Cập Nhật Khi Có Phiên Bản Mới (Update Guide)

Khi repository AIAgent trên GitHub có các bản cập nhật mới, anh chỉ cần chạy các lệnh sau để nâng cấp ngay lập tức:

### Trên Claude Code:
```bash
claude plugin marketplace update aiagent
claude plugin update aiagent --scope user
```
*(Hoặc gõ trực tiếp trong cửa sổ chat Claude Code: `/plugin update aiagent`)*

### Trên Codex:
```bash
codex plugin marketplace upgrade aiagent
codex plugin add aiagent@aiagent
```

### Trên Antigravity:
```bash
agy plugin install https://github.com/Quanghau123/AIAgent
agy plugin validate /path/to/AIAgent
```

---

## 6. Quy Tắc Cốt Lõi Khi Làm Việc Cùng AIAgent

- **Không tự ý tạo migration**: Agent chỉ viết cấu hình Entity và Fluent API. Bạn là người kiểm tra và chủ động gõ lệnh migration.
- **Set-based over Tracking**: Xử lý xóa/sửa hàng loạt luôn dùng `ExecuteDeleteAsync` / `ExecuteUpdateAsync` thay vì nạp vào RAM.
- **Fail-Fast & Không Zombie Lock**: Giữ khối lock phân tán $< 500ms$, cấm gọi API bên ngoài trong phạm vi lock.
