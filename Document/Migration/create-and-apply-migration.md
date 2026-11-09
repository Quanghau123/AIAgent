# Tạo và áp dụng migration

## Tạo migration đầu tiên

### Visual Studio — Package Manager Console

```powershell
Add-Migration Init `
  -Project src\Migrators\Migrators.PostgreSql `
  -StartupProject src\Web `
  -Context ApplicationDbContext
```

### .NET CLI

```powershell
dotnet ef migrations add Init `
  --project src\Migrators\Migrators.PostgreSql `
  --startup-project src\Web `
  --context ApplicationDbContext
```

## Áp dụng migration vào database

### Visual Studio — Package Manager Console

```powershell
Update-Database -Context ApplicationDbContext
```

### .NET CLI

```powershell
dotnet ef database update `
  --project src\Migrators\Migrators.PostgreSql `
  --startup-project src\Web `
  --context ApplicationDbContext
```

## Tạo migration sau khi thêm hoặc sửa entity

Thay `<MIGRATION_NAME>` bằng tên mô tả thay đổi, ví dụ `AddRedemption`.

```powershell
dotnet ef migrations add <MIGRATION_NAME> `
  --project src\Migrators\Migrators.PostgreSql `
  --startup-project src\Web `
  --context ApplicationDbContext
```
