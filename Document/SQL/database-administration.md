# Quản lý kết nối và xóa database

## Đóng tất cả kết nối đang sử dụng database

```sql
SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE datname = 'database_name';
```

> [!CAUTION]
> Lệnh này ngắt các phiên đang kết nối tới database, có thể làm gián đoạn ứng dụng hoặc thao tác của người dùng.

## Xóa database

```sql
DROP DATABASE database_name;
```

> [!CAUTION]
> `DROP DATABASE` xóa toàn bộ database. Hãy kiểm tra tên database và bản sao lưu trước khi chạy.
