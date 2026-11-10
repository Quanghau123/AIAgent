# QUICKSTART INTEGRATION - TÍCH HỢP AIAGENT TRONG 5 PHÚT

Tài liệu này hướng dẫn cách tích hợp và kích hoạt toàn bộ sức mạnh của plugin **AIAgent** vào bất kỳ dự án C# / .NET nào một cách nhanh nhất, mượt mà nhất, chỉ với 1 lệnh cài đặt duy nhất.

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

---

## 2. Nguyên Tắc Cấp Quyền & Tự Chủ Thực Thi (Full Autonomy)

Trong hệ sinh thái AIAgent:
- **Cho phép toàn bộ quyền thực thi công cụ**: Cả trên Codex và Claude Code, Agent được toàn quyền chủ động đọc file, ghi file, sửa mã nguồn, thực thi terminal/CLI (`dotnet build`, `dotnet test`, `git`), rà soát log mà **không cần hỏi xin phép quyền công cụ**.
- **Chỉ dừng lại hỏi khi nào?**: Agent CHỈ dừng lại hỏi người dùng khi gặp **điểm mờ nghiệp vụ chưa rõ ràng**, các rủi ro vận hành cần xác minh thực tế, hoặc tại cổng duyệt kế hoạch (Phase Plan Gate).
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

## 4. Cách Sử Dụng Ngay Lập Tức

Khi plugin đã kích hoạt, bạn có thể dùng ngay các Slash Commands chuyên trách:

1. **Phát triển tính năng / Sửa lỗi / Refactor**:
   ```text
   /aiagent-flow Thêm chức năng phân trang và lọc cho danh sách hóa đơn theo ngày tạo
   ```
   *Agent sẽ tự động nhận diện nhánh (Nhánh 1: Tính năng mới), khảo sát kiến trúc, thiết kế database và chia nhỏ phase.*

2. **Soát lỗi & Review chất lượng mã nguồn**:
   ```text
   /aiagent-review
   ```
   *Agent sẽ quét toàn bộ git diff hiện tại qua 5 chiều (Kiến trúc, Hiệu năng, Bảo mật, Độc lập luồng, Cú pháp) và xuất báo cáo xếp hạng Critical $\rightarrow$ Low ở chế độ Read-Only an toàn tuyệt đối.*

3. **Cấu hình & Tích hợp nhanh**:
   ```text
   /aiagent-setup
   ```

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

---

## 6. Quy Tắc Cốt Lõi Khi Làm Việc Cùng AIAgent

- **Không tự ý tạo migration**: Agent chỉ viết cấu hình Entity và Fluent API. Bạn là người kiểm tra và chủ động gõ lệnh migration.
- **Set-based over Tracking**: Xử lý xóa/sửa hàng loạt luôn dùng `ExecuteDeleteAsync` / `ExecuteUpdateAsync` thay vì nạp vào RAM.
- **Fail-Fast & Không Zombie Lock**: Giữ khối lock phân tán $< 500ms$, cấm gọi API bên ngoài trong phạm vi lock.
