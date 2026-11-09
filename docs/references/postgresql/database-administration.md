# Quản lý kết nối và xóa database

Các lệnh terminate session và `DROP DATABASE` có thể gây gián đoạn hoặc mất dữ liệu. Không chạy chúng tự động và không dùng runbook này thay cho quy trình vận hành đã phê duyệt.

## Pre-check

1. Xác nhận environment, database đích, owner và lý do vận hành; tránh thao tác trên production nếu không có change approval.
2. Kiểm tra tên database và session hiện tại; không kết nối vào database sẽ bị xóa.
3. Xác nhận backup có thể khôi phục, retention và kế hoạch rollback/recovery.
4. Thông báo người dùng/ứng dụng bị ảnh hưởng, chọn maintenance window phù hợp.
5. Cần explicit confirmation ngay trước thao tác terminate hoặc drop.

## Kiểm tra session

```sql
SELECT pid, usename, application_name, client_addr, state
FROM pg_stat_activity
WHERE datname = '<database-name>'
ORDER BY backend_start;
```

Chỉ terminate PID đã được review, không dùng truy vấn rộng không loại trừ session quản trị cần thiết:

```sql
SELECT pg_terminate_backend(<pid>);
```

## Xóa database

Sau khi pre-check hoàn tất và có confirmation:

```sql
DROP DATABASE <database-name>;
```

Không thay placeholder bằng tên database cho đến khi owner xác nhận một lần cuối.

## Recovery

`DROP DATABASE` không có rollback SQL trực tiếp. Recovery phụ thuộc bản backup đã được kiểm chứng và runbook restore riêng. Nếu pre-check chưa đầy đủ, dừng lại thay vì chạy lệnh.

## Verify

```sql
SELECT datname
FROM pg_database
WHERE datname = '<database-name>';
```

Xác nhận kết quả với owner, trạng thái backup/recovery và service phụ thuộc trước khi đóng change.
