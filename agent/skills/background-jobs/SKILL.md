name: background-jobs
description: Pattern thiết kế background jobs/workers cho backend .NET: scheduler, hosted service, recurring job, scope management, idempotency, retry, concurrency, và side-effect safety. Load khi tạo/sửa Hangfire job, IHostedService, cron job, queue consumer, hoặc cleanup worker.

# Background Jobs / Workers Pattern

> Nếu repo có `Infrastructure/Facades/BackgroundJobs`, Redis stream workers hoặc job facade tương tự, đọc thêm `agent/skills/facade-reuse/SKILL.md` trước khi implement; ưu tiên Startup/settings/worker base có sẵn thay vì tự cấu hình scheduler/worker mới.

## Project Binding Section

| Placeholder | Project-specific value |
|---|---|
| `<JobFramework>` | Hangfire / Quartz / IHostedService / queue consumer / cron wrapper |
| `<CompositionRoot>` | Startup.cs / Program.cs / DependencyInjection.cs |
| `<JobSettings>` | Options class cho job framework |
| `<RecurringJobSettings>` | Cấu hình recurring jobs nếu có |
| `<UnitOfWorkAbstraction>` | Repository / UoW abstraction |
| `<CurrentClock>` | Abstraction thời gian nếu có |
| `<DistributedLock>` | Lock abstraction nếu có |

---

## Nguyên tắc cốt lõi

- Background job là application boundary cho việc chạy ngoài request HTTP.
- Job phải mỏng: nhận trigger, tạo scope, gọi service/use-case phù hợp.
- Mọi side effect phải idempotent hoặc có cơ chế giảm duplicate hợp lý.
- Không phải job nào cũng cần cùng mức retry, lock, hay transaction.

---

## Chọn mô hình background phù hợp

### Recurring job / scheduler

Phù hợp khi:

- cleanup định kỳ
- sync định kỳ
- báo cáo định kỳ
- maintenance task

### Queue / message-driven worker

Phù hợp khi:

- cần xử lý bất đồng bộ theo event/job item
- cần scale consumer
- cần retry theo từng message

### Plain `IHostedService` / `BackgroundService`

Phù hợp khi:

- giữ kết nối dài như MQTT/socket/subscription
- polling loop đơn giản
- worker nội bộ không cần dashboard/scheduler phức tạp

Rules:

- Không dùng recurring scheduler cho bài toán cần durability từng message nếu queue phù hợp hơn.
- Không dùng queue chỉ để thay timer đơn giản nếu không có nhu cầu scale/retry phức tạp.

---

## Registration & Startup

- Bind options ở startup/composition root.
- Framework-specific registration nằm ở infrastructure composition root.
- Job implementation không tự đọc config trực tiếp nếu có thể inject options/abstraction.

---

## Scope Management

Với background processing, scope thường phải tạo theo từng job/message/iteration.

Phù hợp:

- mỗi message một scope
- mỗi recurring execution một scope

Không phù hợp:

- giữ scoped service sống xuyên suốt cả hosted service lifetime

---

## Job Body Pattern

Job method nên:

1. guard điều kiện đầu vào
2. tạo scope nếu framework chưa tạo
3. resolve service/use-case
4. thực hiện business logic
5. log outcome cần thiết

Không nên:

- nhét business logic dài trực tiếp vào job class
- query DB và external service trộn lẫn vô tổ chức

---

## Idempotency & Duplicate Safety

Không phải job nào cũng cần cơ chế giống nhau.

### Dùng idempotent logic khi:

- same job có thể chạy lại an toàn
- effect là upsert / recompute / mark-by-state

### Dùng distributed lock khi:

- job không được chạy đồng thời trên nhiều node
- side effect không chịu được overlap

### Dùng unique job key / de-dup record khi:

- mỗi logical job chỉ nên xử lý một lần
- queue có at-least-once delivery

Rules:

- Retry không được biến thành duplicate side effect ngoài ý muốn.
- Nếu không thể idempotent hoàn toàn, phải ghi rõ compensating action hoặc duplicate guard.

---

## Retry Strategy

Không ép mọi job cùng một retry policy.

- transient external error: nên retry có backoff
- validation/domain error: thường không retry
- duplicate/conflict đã biết: có thể skip hoặc mark handled
- poison message: nên dead-letter/quarantine nếu framework hỗ trợ

Rules:

- Không retry vô hạn mà không có quan sát hoặc giới hạn.
- Retry policy phải bám loại lỗi, không chỉ “catch rồi throw lại”.

---

## Concurrency & Long-running Jobs

- Với recurring job, cân nhắc lock hoặc single-execution guard nếu overlap nguy hiểm.
- Với long-running worker, hỗ trợ `CancellationToken`.
- Với batch lớn, chia chunk để giảm memory/transaction scope.

---

## Transaction & Side Effects

Không phải job nào cũng nên gói mọi thứ trong một transaction lớn.

Phù hợp dùng transaction khi:

- nhiều DB write phải atomic

Không phù hợp khi:

- có external call dài
- batch rất lớn
- mỗi item có thể commit độc lập tốt hơn

Khi có cả DB và external side effects:

- cân nhắc outbox pattern
- hoặc persist state trước, publish/execute sau theo workflow rõ

---

## Observability

- Log bắt đầu/kết thúc job quan trọng
- Có job id / correlation id nếu framework hỗ trợ
- Log count, duration, error class
- Không log payload nhạy cảm bừa bãi

---

## Nếu project dùng framework cụ thể

### Nếu dùng Hangfire

- Dùng Hangfire cho recurring job, fire-and-forget, dashboard, retry policy theo job framework.
- Registration nằm ở startup/composition root.
- Recurring job nên map từ settings/config thay vì hard-code cron expression rải rác.

### Nếu dùng `IHostedService` / `BackgroundService`

- Phù hợp cho loop dài, subscription, polling, maintenance worker nhẹ.
- Tự quản lý scope per iteration/message.
- Cần đặc biệt chú ý shutdown/cancellation.

### Nếu dùng queue consumer framework

- Tách message envelope, handler, retry, dead-letter.
- Handler business không nên biết quá nhiều về framework transport.

---

## Mẫu code

### Mẫu recurring job registration

```csharp
public static IServiceCollection AddBackgroundJobs(this IServiceCollection services, IConfiguration configuration)
{
    services.AddOptions<JobSettings>()
        .BindConfiguration(nameof(JobSettings))
        .ValidateDataAnnotationsRecursively()
        .ValidateOnStart();

    return services;
}
```

### Mẫu hosted service tạo scope theo từng iteration

```csharp
public sealed class CleanupWorker(
    IServiceScopeFactory scopeFactory,
    ILogger<CleanupWorker> logger) : BackgroundService
{
    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        while (!stoppingToken.IsCancellationRequested)
        {
            try
            {
                using IServiceScope scope = scopeFactory.CreateScope();
                ICleanupService cleanupService = scope.ServiceProvider.GetRequiredService<ICleanupService>();

                await cleanupService.RunAsync(stoppingToken);
            }
            catch (Exception ex)
            {
                logger.LogError(ex, "Cleanup worker failed");
            }

            await Task.Delay(TimeSpan.FromMinutes(5), stoppingToken);
        }
    }
}
```

### Mẫu job class mỏng

```csharp
public sealed class RebuildDashboardJob(
    IDashboardRebuildService dashboardRebuildService,
    ILogger<RebuildDashboardJob> logger)
{
    public async Task ExecuteAsync(CancellationToken cancellationToken = default)
    {
        logger.LogInformation("Dashboard rebuild started");
        await dashboardRebuildService.ExecuteAsync(cancellationToken);
        logger.LogInformation("Dashboard rebuild completed");
    }
}
```

---

## Things to Avoid

| Rule | Why |
| --- | --- |
| Nhét business logic trực tiếp vào job class | Khó test và khó reuse |
| Giữ scoped dependency sống suốt hosted service lifetime | Sai lifetime |
| Retry mọi exception giống nhau | Dễ tạo duplicate hoặc tốn tài nguyên |
| Chạy recurring job chồng nhau mà không có guard | Dễ race condition |
| Một transaction ôm cả batch lớn và external I/O | Dễ timeout / lock / rollback lớn |
| Không forward `CancellationToken` | Dừng service kém an toàn |
