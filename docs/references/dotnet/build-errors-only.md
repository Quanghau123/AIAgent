# Build và chỉ hiển thị lỗi

Dùng tên solution thực tế của repository; không giả định tên file hoặc process từ dự án khác.

## Pre-check

1. Xác định solution bằng `Get-ChildItem -Filter *.sln` hoặc theo hướng dẫn repository.
2. Kiểm tra process giữ lock trước: `Get-Process dotnet -ErrorAction SilentlyContinue`.
3. Hỏi owner hoặc kiểm tra môi trường để biết process có thuộc build/debug hiện tại hay không.
4. Cần explicit confirmation trước khi dừng bất kỳ process nào.

## Lọc lỗi build

```powershell
dotnet build .\<solution-name>.sln --no-restore 2>&1 |
    Select-String -Pattern ': error '
```

## Xử lý process đang giữ lock

Ưu tiên đóng IDE, test host hoặc process cụ thể theo cách bình thường. Chỉ khi đã xác định PID thuộc phiên local có thể dừng có scope:

```powershell
Stop-Process -Id <process-id>
```

Không dùng `Stop-Process -Force` hoặc dừng toàn bộ process theo tên làm mặc định.

## Verify

```powershell
dotnet build .\<solution-name>.sln --no-restore
Get-Process dotnet -ErrorAction SilentlyContinue
```

Nếu lỗi còn lại, lưu output lỗi tối thiểu cần thiết; không đưa connection string, token hay dữ liệu production vào ticket/log.
