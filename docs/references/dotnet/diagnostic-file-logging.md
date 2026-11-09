# Diagnostic File Logging

File logging chẩn đoán là lựa chọn có điều kiện, không phải mặc định bắt buộc cho mọi dự án. Chỉ bật cho một sự cố hoặc luồng đã được xác định, trong thời gian giới hạn và với dữ liệu đã được giảm thiểu.

## Safety baseline

- Default phải là `Enabled: false` ở môi trường có dữ liệu thật.
- Chỉ log allowlist field cần để điều tra; redact password, token, cookie, API key, header authorization, connection string, dữ liệu cá nhân và payload nhạy cảm.
- Đặt kích thước tối đa mỗi file, số file tối đa, retention ngắn hạn và cơ chế xóa an toàn.
- Chỉ lưu ở location có access control phù hợp; không gửi file diagnostic vào source control hay kênh công khai.
- Ghi Trace ID, thời điểm và outcome thay vì full snapshot không giới hạn.

## Cấu hình minh họa

```json
{
  "DiagnosticLogging": {
    "Enabled": false,
    "LogDirectory": "logs/diagnostics",
    "MaxFileBytes": 1048576,
    "MaxRetainedFiles": 20,
    "RetentionHours": 24
  }
}
```

Mỗi project cần xác nhận giới hạn phù hợp với chính sách bảo mật và vận hành của họ.

## Triển khai

1. Kiểm tra feature flag trước khi tạo chuỗi, serialize hay truy cập file.
2. Tạo bản ghi có cấu trúc với operation, timestamp UTC, trace ID và outcome.
3. Serialize DTO diagnostic riêng đã allowlist field, không serialize trực tiếp request, response, exception context hoặc aggregate domain.
4. Ghi atomically vào thư mục do cấu hình kiểm soát; xử lý lỗi ghi log để không che khuất lỗi nghiệp vụ.
5. Dọn file theo retention và quota đã cấu hình.

## Quy trình điều tra

1. Xác nhận incident, môi trường và data classification với owner trước khi bật cờ.
2. Bật scope nhỏ nhất, tái hiện lỗi có kiểm soát và theo dõi dung lượng.
3. Tắt cờ ngay khi đủ bằng chứng; review file theo access policy rồi xóa theo retention.
4. Không sao chép raw file diagnostic ra ngoài boundary được phê duyệt.

## Verify

- Xác nhận cờ mặc định là tắt và chỉ scope cần thiết được bật.
- Kiểm tra file không chứa secret, PII hoặc authorization data.
- Kiểm tra giới hạn kích thước, số lượng và retention hoạt động.
- Xác nhận quyền đọc thư mục log chỉ dành cho role cần thiết.

Cần explicit confirmation của owner trước khi bật diagnostic logging trên môi trường có dữ liệu thật.
