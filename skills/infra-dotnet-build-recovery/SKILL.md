---
name: infra-dotnet-build-recovery
description: "Cẩm nang khắc phục lỗi build và test trong .NET: giải phóng file lock của MSBuild/VBCSCompiler, dọn dẹp bin/obj an toàn, xử lý xung đột NuGet và build cô lập."
---

# Zero-Downtime .NET Build & Test Recovery

Skill này cung cấp quy trình chẩn đoán và xử lý dứt điểm các sự cố kẹt build, file bị khóa (file lock), lỗi trình biên dịch ngầm hoặc xung đột cache khi chạy `dotnet build` và `dotnet test`.

---

## 1. Dấu Hiệu Nhận Biết Sự Cố Kẹt Build

Khi gặp một trong các thông báo lỗi sau, **đừng cố chạy lại lệnh build nhiều lần** vì nguyên nhân là tiến trình nền đang giữ lock tài nguyên:

- `MSB3021: Unable to copy file ... because it is being used by another process.`
- `MSB3491: Could not write lines to file "...*.FileListAbsolute.txt". Access to the path is denied.`
- `The process cannot access the file '...*.GlobalUsings.g.cs' because it is being used by another process.`
- Lỗi liên quan đến `VBCSCompiler.exe`, `MSBuild.exe`, `testhost.exe` vẫn chạy ngầm sau khi test bị ngắt đột ngột.

---

## 2. Quy Trình Cứu Hộ Tự Động 3 Cấp Độ

Thực hiện lần lượt từ cấp độ nhẹ đến cấp độ triệt để:

### Cấp Độ 1: Giải Phóng Compiler Server & Tiến Trình Giữ Lock (Nhanh & An Toàn)
Hầu hết các lỗi lock xuất phát từ trình biên dịch dùng chung (Shared Compilation) hoặc test runner bị treo.

> **Cảnh báo an toàn tiến trình (Process Isolation Guardrail).**
> - **Luôn ưu tiên `dotnet build-server shutdown` trước**. Lệnh này tắt an toàn tiến trình MSBuild, Roslyn và Razor của .NET CLI mà không ảnh hưởng IDE khác.
> - **Thận trọng với `taskkill`**. Lệnh `taskkill /F /IM` diệt tiến trình toàn máy, dễ làm sập IDE đang mở. Chỉ dùng khi shutdown không giải phóng được lock.

```powershell
# 1. Tắt toàn bộ build server nền của .NET CLI (Ưu tiên số 1, an toàn tuyệt đối)
dotnet build-server shutdown

# 2. (Chỉ khi bước 1 không giải phóng được lock) Dừng tiến trình biên dịch bị treo
taskkill /F /IM VBCSCompiler.exe 2>$null
taskkill /F /IM testhost.exe 2>$null
taskkill /F /IM csc.exe 2>$null

# 3. Thử build lại với cờ tắt chia sẻ tiến trình biên dịch
dotnet build /p:UseSharedCompilation=false
```

---

### Cấp Độ 2: Dọn Dẹp Thư Mục `bin/obj` Của Project Bị Kẹt
Nếu cấp độ 1 chưa xử lý được, có thể file trong `obj/` bị đánh dấu thuộc tính Read-Only hoặc file index bị hỏng.

**Quy tắc an toàn tuyệt đối:**
- **CẤM** chạy `git clean -fdx` vì lệnh này sẽ xóa sạch các file cấu hình cục bộ (`appsettings.Development.json`), file migration chưa commit hoặc tài liệu dự án.
- **CHỈ** dọn dẹp thư mục `bin` và `obj` của đúng project đang gặp sự cố.

```powershell
# Giả sử project bị lỗi là src/Web/Web.csproj:
$targetDir = ".\src\Web"

# Bỏ cờ Read-Only nếu có
attrib -R "$targetDir\obj\*" /S /D 2>$null

# Xóa triệt để bin và obj
Remove-Item -Recurse -Force "$targetDir\bin" -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force "$targetDir\obj" -ErrorAction SilentlyContinue

# Build lại với chế độ cô lập
dotnet build "$targetDir\Web.csproj" /p:UseSharedCompilation=false /p:BuildInParallel=false
```

---

### Cấp Độ 3: Làm Sạch Cache NuGet & Khôi Phục Solution Toàn Diện
Áp dụng khi gặp lỗi xung đột gói thư viện, tải dở dang file `.nupkg`, hoặc SDK version mismatch.

```powershell
# 1. Dọn sạch cache NuGet máy cục bộ
dotnet nuget locals all --clear

# 2. Xóa các file tạm của toàn bộ solution (chỉ bin và obj)
Get-ChildItem -Path . -Include bin,obj -Recurse -Directory | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

# 3. Restore lại các package với cờ không dùng cache
dotnet restore --no-cache

# 4. Build lại toàn bộ solution ở chế độ tuần tự
dotnet build --no-incremental /p:UseSharedCompilation=false /p:BuildInParallel=false
```

---

## 3. Các Cờ Build Cô Lập Cần Ghi Nhớ

Khi chạy build hoặc test trong môi trường CI/CD hoặc môi trường AI agent tự động, hãy ưu tiên bổ sung các tham số sau để triệt tiêu 100% rủi ro race condition giữa các tiến trình:

| Tham số | Ý nghĩa & Tác dụng |
|---|---|
| `/p:UseSharedCompilation=false` | Tắt việc giữ tiến trình `VBCSCompiler` ngầm, giải phóng RAM ngay sau khi biên dịch xong. |
| `/p:BuildInParallel=false` | Biên dịch các project tuần tự, tránh tình trạng 2 project cùng tranh chấp ghi đè 1 file DLL chung. |
| `/nodeReuse:false` | Không tái sử dụng tiến trình MSBuild node, ngăn ngừa lock file sau khi lệnh kết thúc. |
| `--no-incremental` | Buộc build lại toàn bộ code mới, tránh cache dở dang của compiler. |

---

## 4. Checklist Tự Kiểm Tra Sau Khi Cứu Hộ

- [ ] Đã chạy `dotnet build-server shutdown`?
- [ ] Không còn tiến trình `VBCSCompiler.exe` hoặc `testhost.exe` nào chạy ngầm trong Task Manager?
- [ ] Chỉ xóa thư mục `bin/obj` có chủ đích, không xóa nhầm file mã nguồn hoặc file cấu hình?
- [ ] Lệnh `dotnet build` chạy thành công với exit code `0`?
- [ ] Nếu vẫn lỗi: Đã ghi nhận nguyên nhân chính xác (mismatch SDK trong `global.json` hoặc syntax error) vào báo cáo?

## Done when:
- Các tiến trình kẹt lock đã được giải phóng và giải pháp build/test chạy thành công với exit code 0.

## Next step:
- Tiếp tục quy trình kiểm thử focused hoặc chạy lệnh build/test bình thường.
