# Định dạng kết quả truy vấn thành JSON

Sử dụng `jsonb_agg`, `to_jsonb` và `jsonb_pretty` để gom kết quả truy vấn thành JSON dễ đọc.

```sql
SELECT jsonb_pretty(jsonb_agg(to_jsonb(result))) AS data
FROM (
    -- Nội dung truy vấn
) AS result;
```
