# Build và chỉ hiển thị lỗi

Lệnh PowerShell sau chạy build solution và chỉ giữ lại các dòng báo lỗi:

```powershell
dotnet build .\BE-Ops-Service.sln --no-restore 2>&1 |
    Select-String -Pattern ': error '
```

1. Tắt process dotnet đang chạy

PowerShell:

Get-Process dotnet -ErrorAction SilentlyContinue

Nếu có process, kill:

Get-Process dotnet -ErrorAction SilentlyContinue | Stop-Process -Force

Sau đó kiểm tra:

Get-Process Web -ErrorAction SilentlyContinue

Nếu có process Web liên quan project thì:

Get-Process Web -ErrorAction SilentlyContinue | Stop-Process -Force
