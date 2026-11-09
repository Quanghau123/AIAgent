---
name: infra-dotnet-build-recovery
description: Quy trình xử lý `dotnet build/test` lỗi do lock `bin/obj`, MSBuild server, VBCSCompiler/csc, read-only files hoặc không ghi được generated files. Load khi build fail với access denied, file locked, GlobalUsings.g.cs, FileListAbsolute.txt, hoặc user yêu cầu cleanup build trước khi chạy lại.
---

# Dotnet Build Recovery

Skill này dùng khi build/test .NET bị kẹt bởi compiler/build server hoặc file `bin/obj` bị lock.

## Dấu Hiệu Cần Dùng

- `Access to the path is denied`
- Không ghi được `*.GlobalUsings.g.cs`
- Không ghi được `*.csproj.FileListAbsolute.txt`
- File trong `obj` read-only
- `MSBuild.exe`, `dotnet.exe`, `VBCSCompiler.exe`, `csc.exe` giữ lock
- Build chạy lại nhiều lần vẫn fail cùng lỗi lock/generated file

## Quy Trình An Toàn

Chạy từ root repo cần build, ví dụ thư mục backend hiện tại hoặc repo đích user đang yêu cầu.

```powershell
dotnet build-server shutdown
taskkill /F /IM dotnet.exe 2>$null
taskkill /F /IM MSBuild.exe 2>$null
taskkill /F /IM VBCSCompiler.exe 2>$null
taskkill /F /IM csc.exe 2>$null
attrib -R .\src\Migrators\Migrators.MySql\obj\* /S /D
Remove-Item -Recurse -Force .\src\Migrators\Migrators.MySql\bin -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force .\src\Migrators\Migrators.MySql\obj -ErrorAction SilentlyContinue
dotnet build /p:UseSharedCompilation=false
```

## Khi Áp Dụng Cho Repo Khác

- Chỉ đổi path migrator/module bị lock.
- Nếu lỗi nằm ở project khác, cleanup đúng `bin/obj` của project đó.
- Không xóa source, migration file, config, hoặc thư mục ngoài `bin/obj`.
- Nếu cần cleanup nhiều project, liệt kê rõ từng path trước khi xóa.

## Codex/Agent Notes

- `taskkill` và `Remove-Item -Recurse` có tính phá tiến trình/file build output; nếu môi trường yêu cầu approval, xin approval trước.
- Không chạy `git clean` để xử lý build lock.
- Không dùng `git reset --hard`.
- Sau cleanup, build với `/p:UseSharedCompilation=false`.
- Nếu vẫn fail, ghi command và lỗi chính vào `docs/report/`.

## Build/Test Variants

Build solution:

```powershell
dotnet build /p:UseSharedCompilation=false
```

Build project cụ thể:

```powershell
dotnet build .\src\Web\Web.csproj /p:UseSharedCompilation=false
```

Test project cụ thể:

```powershell
dotnet test .\tests\<TestProject>\<TestProject>.csproj /p:UseSharedCompilation=false
```

## Checklist

- [ ] Đã shutdown build server.
- [ ] Đã dừng process compiler/build liên quan nếu bị lock.
- [ ] Chỉ cleanup `bin/obj`.
- [ ] Đã bỏ read-only attribute cho `obj` bị lỗi nếu cần.
- [ ] Build/test lại với `UseSharedCompilation=false`.
- [ ] Nếu fail tiếp, cập nhật report với lỗi chính.
