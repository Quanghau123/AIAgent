# Runbook bảo trì trigger

Dùng khi trigger cần tạm dừng để thực hiện bảo trì đã được phê duyệt. Không áp dụng trực tiếp cho một schema, table hay trigger cụ thể từ dự án khác.

## Pre-check

1. Xác nhận environment, schema, table, trigger list, owner và maintenance window.
2. Đọc mục đích của từng trigger, dữ liệu phụ thuộc và cơ chế đồng bộ/bù dữ liệu.
3. Ghi nhận trạng thái trigger hiện tại và backup/rollback plan.
4. Đảm bảo chỉ role được cấp quyền tối thiểu mới thực hiện thay đổi.
5. Lấy explicit confirmation trước khi disable trigger.

## Ghi nhận trạng thái

```sql
SELECT tgname, tgenabled
FROM pg_trigger
WHERE tgrelid = '<schema-name>.<table-name>'::regclass
  AND NOT tgisinternal;
```

## Tạm dừng và bật lại

Dùng chính xác table/trigger đã được xác nhận:

```sql
ALTER TABLE <schema-name>.<table-name>
DISABLE TRIGGER <trigger-name>;

-- Thực hiện bảo trì đã được review, trong maintenance window.

ALTER TABLE <schema-name>.<table-name>
ENABLE TRIGGER <trigger-name>;
```

Luôn đặt bước bật lại trigger trong checklist hoàn tất. Nếu có nhiều trigger, thực hiện và ghi nhận từng trigger để tránh bỏ sót.

## Recovery

Nếu maintenance thất bại hoặc phát hiện mất đồng bộ, dừng các thay đổi tiếp theo, bật lại trigger, đánh giá dữ liệu ảnh hưởng và chạy quy trình reconcile/restore đã được owner duyệt. Không tự suy đoán hoặc chạy đồng bộ bù không có kế hoạch.

## Verify

```sql
SELECT tgname, tgenabled
FROM pg_trigger
WHERE tgrelid = '<schema-name>.<table-name>'::regclass
  AND NOT tgisinternal;
```

Xác nhận trigger đã enabled, kiểm tra luồng ghi thử an toàn theo acceptance criteria và nhận confirmation từ owner trước khi kết thúc maintenance window.
