# Xử lý conflict Model Snapshot

Áp dụng khi file Model Snapshot do EF Core tạo bị conflict trong merge.

## Pre-check

1. Xác nhận migration project, DbContext và branch đang merge.
2. Xem danh sách migration của cả hai phía và xác định migration nào đã áp dụng ở môi trường shared.
3. Không dùng thao tác remove/recreate cho migration đã chia sẻ nếu chưa có confirmation từ owner.

## Quy trình

1. Không chọn **Accept Both** cho snapshot generated.
2. Chọn phiên bản snapshot theo branch đã được nhóm xác nhận, sau đó để EF Core tạo lại snapshot qua migration được review.
3. Không sửa snapshot thủ công trừ khi maintainer của migration framework đã xác nhận cách sửa.
4. Khi cần lấy một phía, dùng placeholder path của repository hiện tại:

   ```bash
   git checkout --theirs -- <migration-project>/Migrations/<db-context>ModelSnapshot.cs
   ```

5. Review migration mới và thứ tự migration trước khi tạo hoặc áp dụng bất kỳ migration tiếp theo nào.

## Recovery

Nếu merge state chưa hoàn tất, dùng `git merge --abort` hoặc quy trình merge của repository để quay lại trạng thái trước merge. Không xóa migration để "làm sạch" conflict.

## Verify

```powershell
dotnet ef migrations list --project <migration-project> --startup-project <startup-project> --context <db-context>
dotnet build <solution-or-project>
```

Chỉ cập nhật database sau khi Verify migration order và có explicit confirmation cho database đích.
