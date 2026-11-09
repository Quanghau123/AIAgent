# Hoàn tác code về trạng thái của commit cũ

Phương án này tạo một commit hoàn tác mới, không viết lại lịch sử và không cần force push.

## Các bước thực hiện

| Bước | Lệnh                                                        | Mục đích / ghi chú                                                                                      |
| -----: | ------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------- |
|      1 | `git revert --abort`                                       | Hủy thao tác revert đang dang dở. Có thể bỏ qua nếu Git báo không có revert đang diễn ra.      |
|      2 | `git fetch origin debug`                                   | Cập nhật trạng thái mới nhất của branch`debug` trên remote.                                       |
|      3 | `git switch debug`                                         | Chuyển sang branch cần hoàn tác.                                                                        |
|      4 | `git diff --binary <COMMIT_CU> HEAD \| git apply -R`        | Tạo và áp dụng patch ngược để đưa nội dung hiện tại về giống commit cũ.                     |
|      5 | `git add -A`                                               | Stage toàn bộ thay đổi do patch ngược tạo ra.                                                        |
|      6 | `git commit -m "Revert debug branch to <COMMIT_CU> state"` | Tạo commit hoàn tác mới.                                                                                |
|      7 | `git push origin debug`                                    | Đẩy commit hoàn tác lên remote mà không cần`--force`.                                             |
|      8 | `git diff --stat <COMMIT_CU> HEAD`                         | Xác minh nội dung hiện tại đã khớp commit cũ. Không có output nghĩa là không còn khác biệt. |

## Mẫu lệnh hoàn chỉnh

```powershell
$targetCommit = "1561e24f0fa1db5b4413e1f0634ee421ab35ff89"

git revert --abort
git fetch origin debug
git switch debug
git diff --binary $targetCommit HEAD | git apply -R
git add -A
git commit -m "Revert debug branch to 1561e24f state"
git push origin debug
git diff --stat $targetCommit HEAD
```

> [!IMPORTANT]
> Kiểm tra và lưu lại các thay đổi chưa commit trước khi áp dụng patch ngược hoặc dùng `git reset --hard`.

## Các tình huống thường gặp

| Tình huống                               | Cách xử lý                                                                                                                                                                |
| ------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Revert đang bị conflict                  | Chạy`git revert --abort` trước khi tạo patch.                                                                                                                          |
| Muốn giữ lịch sử và không force push | Dùng phương án patch ngược ở trên.                                                                                                                                   |
| Muốn branch trỏ thẳng về commit cũ    | Dùng`git reset --hard`, nhưng thao tác này viết lại lịch sử và thường cần force push.                                                                          |
| Patch tạo thay đổi không mong muốn    | Nếu chưa commit, chạy`git restore --staged .`, kiểm tra bằng `git diff`, rồi chỉ dùng `git reset --hard HEAD` khi chắc chắn không có thay đổi cần giữ. |
| Commit cũ là merge commit                | Không cần chỉ định`-m 1` vì phương án này so sánh nội dung giữa commit cũ và `HEAD`.                                                                      |
