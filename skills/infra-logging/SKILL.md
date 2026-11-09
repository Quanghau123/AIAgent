---
name: infra-logging
description: "Cẩm nang Structured Logging cấp cao: kỹ thuật Context Enrichment, Correlation ID Middleware, Source Generator [LoggerMessage] và che giấu dữ liệu nhạy cảm."
---

# Production Structured Logging Playbook

Skill này cung cấp quy chuẩn ghi log có cấu trúc (Structured Logging) trong .NET/C#. Mục tiêu cốt lõi: **Biến log thành nguồn dữ liệu có thể truy vấn nhanh chóng, theo dõi luồng request xuyên suốt và bảo vệ an toàn thông tin nhạy cảm.**

---

## 1. Nguyên Tắc Cốt Lõi

1. **Tuyệt đối không dùng String Interpolation**: Luôn dùng Message Template với tham số có tên (`{OrderId}`).
2. **Theo vết bằng Correlation ID**: Mọi request đi vào hệ thống phải được cấp một Trace/Correlation ID và gắn chặt vào mọi dòng log của request đó.
3. **Không ghi log kép (Double-Logging)**: Tầng Service ném lỗi thì không cần ghi log nếu tầng Global Exception Middleware đã ghi nhận đầy đủ.
4. **Vệ sinh dữ liệu nhạy cảm (PII Hygiene)**: Không bao giờ để lộ mật khẩu, JWT token, số thẻ ngân hàng trong log.

---

## 2. So Sánh: Structured Log vs String Interpolation

### Sai lầm (String Interpolation làm mất khả năng tìm kiếm):
```csharp
// ❌ SAI: ElasticSearch / Seq chỉ thấy chuỗi tĩnh, không thể lọc theo OrderId = 123
logger.LogInformation($"Xử lý đơn hàng {orderId} cho khách hàng {customerId}");
```

### Đúng chuẩn Structured Logging:
```csharp
// ✅ ĐÚNG: ElasticSearch tách OrderId và CustomerId thành các trường dữ liệu riêng biệt
logger.LogInformation("Xử lý đơn hàng {OrderId} cho khách hàng {CustomerId}", orderId, customerId);
```

---

## 3. Correlation ID Middleware & Log Context Enrichment

Gắn `CorrelationId` vào phạm vi (`LogContext`) của mỗi HTTP request:

```csharp
public sealed class CorrelationIdMiddleware(RequestDelegate next)
{
    private const string CorrelationHeader = "X-Correlation-ID";

    public async Task InvokeAsync(HttpContext context, ILogger<CorrelationIdMiddleware> logger)
    {
        // 1. Lấy từ Header hoặc sinh mới nếu client chưa gửi
        var correlationId = context.Request.Headers[CorrelationHeader].FirstOrDefault()
            ?? Guid.NewGuid().ToString("N");

        context.Response.Headers[CorrelationHeader] = correlationId;

        // 2. Đẩy CorrelationId vào LogContext của Serilog
        using (LogContext.PushProperty("CorrelationId", correlationId))
        using (LogContext.PushProperty("UserIp", context.Connection.RemoteIpAddress?.ToString()))
        {
            await next(context);
        }
    }
}
```

---

## 4. Tối Ưu Hiệu Năng Với `[LoggerMessage]` Source Generator (.NET 8+)

Đối với các đường dẫn thực thi nóng (Hot Paths) với hàng triệu lượt log mỗi phút, dùng Source Generator để triệt tiêu việc cấp phát bộ nhớ (Zero Allocation) và boxing:

```csharp
public static partial class LogExtensions
{
    [LoggerMessage(
        EventId = 1001,
        Level = LogLevel.Information,
        Message = "Đơn hàng {OrderId} đã thanh toán thành công với số tiền {Amount} {Currency}")]
    public static partial void LogOrderPaid(
        this ILogger logger,
        Guid orderId,
        decimal amount,
        string currency);

    [LoggerMessage(
        EventId = 5001,
        Level = LogLevel.Error,
        Message = "Giao dịch {TransactionId} thất bại do lỗi cổng thanh toán: {ErrorMessage}")]
    public static partial void LogPaymentFailed(
        this ILogger logger,
        Exception ex,
        string transactionId,
        string errorMessage);
}
```

Cách sử dụng trong Service cực kỳ ngắn gọn và nhanh:
```csharp
logger.LogOrderPaid(order.Id, order.TotalAmount, "VND");
```

---

## 5. Che Giấu Dữ Liệu Nhạy Cảm (PII Masking)

Trước khi log các đối tượng Request DTO phức tạp, phải loại bỏ hoặc che mờ các trường nhạy cảm:

```csharp
public static class SensitiveDataMasker
{
    // Che mờ chuỗi chỉ để lại 4 ký tự cuối
    public static string MaskCreditCard(string? cardNumber)
    {
        if (string.IsNullOrWhiteSpace(cardNumber) || cardNumber.Length < 4)
            return "***";

        return string.Concat("****-****-****-", cardNumber.AsSpan(cardNumber.Length - 4));
    }

    public static string MaskEmail(string? email)
    {
        if (string.IsNullOrWhiteSpace(email) || !email.Contains('@'))
            return "***";

        var parts = email.Split('@');
        var name = parts[0];
        var maskedName = name.Length > 2
            ? string.Concat(name.AsSpan(0, 2), "***")
            : "***";

        return $"{maskedName}@{parts[1]}";
    }
}
```

---

## 6. Checklist Tự Kiểm Tra Trước Khi Hoàn Tất

- [ ] Toàn bộ câu lệnh log có dùng message template `{Param}` thay vì dấu `$` không?
- [ ] Các thông tin ngữ cảnh (OrderId, UserId, CorrelationId) có được truyền dưới dạng biến có tên không?
- [ ] Không có mật khẩu, token, hoặc thẻ tín dụng dạng thô xuất hiện trong câu lệnh log?
- [ ] Các lỗi trong khối `catch` có được truyền đối tượng `Exception` vào tham số đầu tiên của `LogError` không?
- [ ] Ứng dụng không bị spam log trùng lặp ở cả tầng Service lẫn Middleware?

## Done when:
- Các thao tác logging đã được chuẩn hóa theo dạng structured log, có ngữ cảnh và bảo mật thông tin nhạy cảm.

## Next step:
- Kiểm tra trực quan trên console hoặc hệ thống log tập trung (Seq / Kibana).
