# Xử lý conflict Model Snapshot

Áp dụng khi file `ApplicationDbContextModelSnapshot.cs` bị conflict trong quá trình merge.

## Quy trình xử lý

1. Không chọn **Accept Both** vì snapshot là file do Entity Framework tự sinh.
2. Trong IDE, chọn **Accept Incoming** để lấy snapshot từ branch `develop`, hoặc chạy:

   ```bash
   git checkout --theirs -- src/Migrators/Migrators.PostgreSql/Migrations/ApplicationDbContextModelSnapshot.cs
   ```

3. Không sửa snapshot thủ công.
4. Kiểm tra migration của branch hiện tại, ví dụ `20260813133454_AddRedemption`.
5. Nếu migration chưa được áp dụng vào database dùng chung, cân nhắc tạo lại sau khi merge hoàn tất.

## Không remove migration khi đang merge

Sau khi merge `develop`, migration của branch hiện tại có thể không còn là migration cuối. Lệnh sau có nguy cơ xóa nhầm migration mới nhất từ `develop`:

```powershell
dotnet ef migrations remove `
  --project src\Migrators\Migrators.PostgreSql `
  --startup-project src\Web
```

> [!WARNING]
> Hãy hoàn tất merge, kiểm tra thứ tự migration và xác nhận database đích trước khi xóa hoặc tạo lại migration.
