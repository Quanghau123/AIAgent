name: logging
description: Pattern logging/observability cho backend .NET: structured logging, level selection, correlation, sensitive data hygiene, background jobs, external integration logs, và khi nào nên dùng metrics/tracing thay vì spam log. Load khi cấu hình logger hoặc thêm log vào flow nghiệp vụ/hạ tầng.

# Logging Pattern

## Nguyên tắc cốt lõi

- Logging phục vụ debug, vận hành, và audit kỹ thuật; không thay thế metrics hay tracing.
- Ưu tiên structured logging.
- Log phải bám intent nghiệp vụ hoặc technical boundary quan trọng, không log cho có.

---

## Chọn level phù hợp

- `Debug`: chi tiết kỹ thuật, chỉ bật khi cần
- `Information`: state transition/operation bình thường quan trọng
- `Warning`: bất thường nhưng flow còn tiếp tục được
- `Error`: operation thất bại
- `Fatal/Critical`: app/component không thể tiếp tục

Không phải mọi exception đều phải log ở mọi layer. Tránh double-log cùng một lỗi nếu outer layer đã log đủ context.

---

## Structured Logging

Ưu tiên:

```csharp
logger.LogInformation("Processed order {OrderId} for tenant {TenantId}", orderId, tenantId);
```

Tránh:

```csharp
logger.LogInformation($"Processed order {orderId} for tenant {tenantId}");
```

---

## Correlation & Context

- HTTP request nên có correlation/trace id
- Background job/message nên có job id / message id nếu có
- Enrich log với app/environment/node/module khi cần

---

## Sensitive Data Hygiene

Không log:

- password
- token/secret/access key
- raw PII nếu không thật sự cần
- full payload nhạy cảm

Nếu cần trace request body, cân nhắc mask/redact trước.

---

## Logging cho DB / External I/O

- Log boundary: bắt đầu/kết thúc operation lớn, latency, failed dependency
- Không spam log cho từng query bình thường ở production
- Query/log chi tiết nên bật theo môi trường hoặc diagnostic mode

---

## Logging trong Background / Integration

- Log connect/disconnect/retry quan trọng
- Log batch size, item count, duration cho job lớn
- Với consumer loop, đừng log thành công cho từng item nếu volume quá cao trừ khi cần audit riêng

---

## Logging vs Metrics vs Tracing

- Dùng log cho chi tiết sự kiện và lỗi
- Dùng metric cho count/rate/latency aggregate
- Dùng tracing cho distributed flow

Không giải quyết mọi vấn đề observability chỉ bằng thêm log.

---

## Nếu project dùng stack cụ thể

### Nếu dùng Serilog

- Tận dụng structured properties, enrichers, sink theo môi trường.
- Có thể route console + Elasticsearch/OpenSearch/file sink tùy deployment.

### Nếu dùng `ILogger<T>`

- Đây vẫn là abstraction nên dùng trong code application/service.
- Không ép business code phụ thuộc trực tiếp logger framework cụ thể.

### Nếu project có OpenTelemetry / APM

- Log nên phối hợp với tracing/correlation thay vì tự phát minh request id riêng nếu stack đã có.

---

## Mẫu code

### Mẫu structured log trong service

```csharp
logger.LogInformation(
    "Rebuilding dashboard for tenant {TenantId} with {WidgetCount} widgets",
    tenantId,
    widgetCount);
```

### Mẫu log error có context

```csharp
try
{
    await externalGateway.SyncAsync(request, cancellationToken);
}
catch (Exception ex)
{
    logger.LogError(ex, "Failed to sync order {OrderId} to external gateway", orderId);
    throw;
}
```

### Mẫu avoid double logging

```csharp
// Inner layer: chỉ log nếu có thêm context kỹ thuật thật sự cần
// Outer middleware/filter: log và map response tập trung
```

---

## Things to Avoid

| Rule | Why |
| --- | --- |
| String interpolation cho structured log | Mất structure/queryability |
| Log cùng một exception ở nhiều layer không thêm context mới | Nhiễu log |
| Log secret/token/PII bừa bãi | Rủi ro bảo mật |
| Debug log quá dày ở production hot path | Tốn chi phí và khó đọc |
| Dùng log thay metric/tracing cho latency trend | Khó vận hành |
