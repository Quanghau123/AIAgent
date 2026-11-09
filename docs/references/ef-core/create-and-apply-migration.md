# Tạo và áp dụng migration

Migration làm thay đổi schema và có thể ảnh hưởng dữ liệu. Hướng dẫn này chỉ mô tả quy trình reviewable; không coi đây là lệnh tự động cho agent.

## Pre-check

1. Xác nhận owner đã yêu cầu tạo hoặc áp dụng migration.
2. Xác định project migration, startup project, DbContext và database đích từ solution hiện tại.
3. Kiểm tra environment, connection source và backup/rollback plan phù hợp.
4. Review model diff và migration được sinh trước khi áp dụng.
5. Lấy explicit confirmation trước khi chạy lệnh database update, đặc biệt ở shared/staging/production environment.

## Tạo migration

```powershell
dotnet ef migrations add <migration-name> `
  --project <migration-project> `
  --startup-project <startup-project> `
  --context <db-context>
```

Dùng tên migration mô tả thay đổi. Review các file migration và snapshot được sinh; không chỉnh SQL generated nếu chưa hiểu ảnh hưởng provider-specific.

## Áp dụng migration

```powershell
dotnet ef database update `
  --project <migration-project> `
  --startup-project <startup-project> `
  --context <db-context>
```

Chạy trước ở môi trường an toàn theo kế hoạch rollout. Với database shared, ưu tiên script migration đã review hoặc quy trình deployment của đội ngũ.

## Recovery

Nếu migration chưa áp dụng ở database shared và cần hủy bản mới nhất, chỉ dùng `dotnet ef migrations remove` sau khi xác nhận migration đó là migration local cuối cùng. Không xóa migration đã được chia sẻ hoặc đã áp dụng; tạo migration forward-fix thay thế.

## Verify

```powershell
dotnet ef migrations list --project <migration-project> --startup-project <startup-project> --context <db-context>
dotnet test <relevant-test-project>
```

Xác nhận schema, ứng dụng và dữ liệu sau rollout theo acceptance criteria. Việc rollback database cần explicit confirmation và runbook riêng đã được duyệt.
