# Định dạng kết quả truy vấn thành JSON

Dùng `jsonb_agg`, `to_jsonb` và `jsonb_pretty` để gom kết quả truy vấn thành JSON dễ đọc.

```sql
SELECT jsonb_pretty(jsonb_agg(to_jsonb(result))) AS data
FROM (
    -- Truy vấn đã được review và giới hạn scope
) AS result;
```

Với dataset lớn hoặc dữ liệu nhạy cảm, giới hạn số dòng/cột, dùng môi trường an toàn và không đưa output chứa PII/secret vào log hoặc ticket công khai.
