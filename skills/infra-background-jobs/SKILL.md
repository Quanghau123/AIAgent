---
name: infra-background-jobs
description: "Cẩm nang xây dựng Background Jobs và Workers chuẩn sản xuất: quản lý scope an toàn, sử dụng PeriodicTimer, chống lặp qua Idempotency và xử lý graceful shutdown."
---

# Production Background Jobs & Workers Playbook

Skill này cung cấp các kiến trúc chuẩn để thực thi tác vụ chạy ngầm trong .NET/C#. Mục tiêu cốt lõi: **Xử lý bất đồng bộ mượt mà, quản lý Service Scope chuẩn xác, không rò rỉ bộ nhớ và không làm mất dữ liệu khi server restart.**

---

## 1. Ba Mô Hình Background Worker Phổ Biến

Tùy vào tính chất tác vụ, lựa chọn 1 trong 3 mô hình sau:

1. **Periodic Loop Worker (`BackgroundService` + `PeriodicTimer`)**:
   - Dành cho các tác vụ định kỳ nội bộ: dọn dẹp rác, đồng bộ trạng thái, kiểm tra expired tokens.
   - Ưu điểm: Nhẹ, không cần database lưu state job.
2. **In-Memory Channel Queue Worker (`System.Threading.Channels`)**:
   - Dành cho mô hình Producer-Consumer tải cao trong 1 node: ghi log bất đồng bộ, gửi email hàng đợi, sinh ảnh thumbnail.
   - Ưu điểm: Hiệu năng cực cao, không block HTTP request thread.
3. **Distributed Scheduler (Hangfire / Quartz)**:
   - Dành cho các tác vụ phân tán, cần retry bền vững, cần cron expression động hoặc dashboard theo dõi.

---

## 2. Quy Tắc Vàng: Quản Lý Service Scope

`BackgroundService` là một **Singleton**. Do đó, **tuyệt đối không bao giờ inject trực tiếp Scoped Service** (như `DbContext`, `IRepository`, `IUserService`) vào Constructor của Worker.

### Sai lầm kinh điển (Scope Leak):
```csharp
// ❌ SAI: Gây vỡ DbContext vì sống suốt vòng đời ứng dụng
public class BadWorker(MyDbContext context) : BackgroundService { ... }
```

### Cách xử lý đúng:
Inject `IServiceScopeFactory`, tạo Scope mới cho từng lần chạy hoặc từng message:
```csharp
// ✅ ĐÚNG: Tạo scope riêng cho từng iteration
using var scope = scopeFactory.CreateScope();
var myService = scope.ServiceProvider.GetRequiredService<IMyScopedService>();
```

---

## 3. Các Mã Nguồn Mẫu Chuẩn Sản Xuất

### 3.1. Periodic Worker với `PeriodicTimer` (.NET 8+) & Graceful Shutdown

Thay thế `Task.Delay` truyền thống bằng `PeriodicTimer` để tránh trôi lệch chu kỳ (timer drift) và hỗ trợ dừng tiến trình an toàn:

```csharp
public sealed class DataCleanupWorker(
    IServiceScopeFactory scopeFactory,
    ILogger<DataCleanupWorker> logger) : BackgroundService
{
    private static readonly TimeSpan Interval = TimeSpan.FromMinutes(15);

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        using var timer = new PeriodicTimer(Interval);
        logger.LogInformation("DataCleanupWorker khởi động với chu kỳ {Interval}", Interval);

        try
        {
            while (!stoppingToken.IsCancellationRequested &&
                   await timer.WaitForNextTickAsync(stoppingToken))
            {
                await DoWorkSafelyAsync(stoppingToken);
            }
        }
        catch (OperationCanceledException)
        {
            logger.LogInformation("DataCleanupWorker nhận tín hiệu dừng an toàn.");
        }
    }

    private async Task DoWorkSafelyAsync(CancellationToken ct)
    {
        try
        {
            using var scope = scopeFactory.CreateScope();
            var cleanupService = scope.ServiceProvider.GetRequiredService<ICleanupService>();
            await cleanupService.CleanExpiredDataAsync(ct);
        }
        catch (Exception ex)
        {
            // Bắt lỗi cục bộ để không làm crash toàn bộ tiến trình Worker
            logger.LogError(ex, "Lỗi xảy ra trong chu kỳ dọn dẹp dữ liệu");
        }
    }
}
```

---

### 3.2. Worker Hàng Đợi Producer-Consumer với `Channel<T>`

Sử dụng `Channel` để đẩy tác vụ nặng ra khỏi luồng xử lý của Web API:

```csharp
// 1. Queue trừu tượng lưu trữ task
public sealed class BackgroundTaskQueue
{
    private readonly Channel<Func<CancellationToken, ValueTask>> _queue =
        Channel.CreateBounded<Func<CancellationToken, ValueTask>>(new BoundedChannelOptions(5000)
        {
            FullMode = BoundedChannelFullMode.Wait
        });

    public async ValueTask QueueBackgroundWorkItemAsync(Func<CancellationToken, ValueTask> workItem)
    {
        ArgumentNullException.ThrowIfNull(workItem);
        await _queue.Writer.WriteAsync(workItem);
    }

    public async ValueTask<Func<CancellationToken, ValueTask>> DequeueAsync(CancellationToken ct)
    {
        return await _queue.Reader.ReadAsync(ct);
    }
}

// 2. Consumer Worker đọc và thực thi tác vụ
public sealed class QueuedHostedService(
    BackgroundTaskQueue taskQueue,
    ILogger<QueuedHostedService> logger) : BackgroundService
{
    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        while (!stoppingToken.IsCancellationRequested)
        {
            try
            {
                var workItem = await taskQueue.DequeueAsync(stoppingToken);
                await workItem(stoppingToken);
            }
            catch (OperationCanceledException) { break; }
            catch (Exception ex)
            {
                logger.LogError(ex, "Lỗi khi xử lý background task trong queue");
            }
        }
    }
}
```

---

### 3.3. Job Mỏng Cho Hangfire & Chống Chạy Trùng Lặp (Idempotent Job)

Job của Hangfire phải mỏng, không nhét business logic phức tạp:

```csharp
public sealed class SyncProductCatalogJob(
    IServiceScopeFactory scopeFactory,
    ILogger<SyncProductCatalogJob> logger)
{
    [AutomaticRetry(Attempts = 3, OnAttemptsExceeded = AttemptsExceededAction.Fail)]
    [DisableConcurrentExecution(timeoutInSeconds: 300)] // Ngăn 2 node cùng chạy 1 lúc
    public async Task ExecuteAsync(CancellationToken ct)
    {
        logger.LogInformation("Bắt đầu đồng bộ danh mục sản phẩm từ ERP...");
        
        using var scope = scopeFactory.CreateScope();
        var syncService = scope.ServiceProvider.GetRequiredService<IProductSyncService>();

        await syncService.SyncAllAsync(ct);

        logger.LogInformation("Đồng bộ danh mục sản phẩm hoàn tất.");
    }
}
```

---

## 4. Xử Lý Poison Message & Bẫy Thất Bại

Khi một message bị lỗi vĩnh viễn (lỗi định dạng dữ liệu, vi phạm ràng buộc khóa ngoại):
1. **Không retry vô hạn**: Thiết lập số lần retry tối đa (ví dụ 3 lần) kèm cơ chế Exponential Backoff.
2. **Dead-Letter Queue (DLQ)**: Khi vượt quá số lần retry, đẩy message vào bảng hoặc queue `DeadLetterMessages` kèm lý do lỗi.
3. **Cảnh báo (Alerting)**: Bắn cảnh báo hoặc ghi log ở mức `LogLevel.Error` để đội vận hành can thiệp thủ công.

---

## 5. Checklist Tự Kiểm Tra Trước Khi Triển Khai

- [ ] Worker có inject nhầm Scoped Service vào Constructor không?
- [ ] Vòng lặp `while` có kiểm tra `stoppingToken.IsCancellationRequested` không?
- [ ] Khối `try-catch` có bao bọc logic thực thi bên trong vòng lặp để tránh chết Worker không?
- [ ] Tác vụ định kỳ có cơ chế chống chạy đè lên nhau (Mutex hoặc Distributed Lock) không?
- [ ] Khi server nhận lệnh tắt (`SIGTERM`), worker có kết thúc êm đẹp không?

## Done when:
- Mã nguồn Worker hoặc Background Job tuân thủ đầy đủ quản lý Service Scope và graceful shutdown.

## Next step:
- Kiểm tra tính ổn định qua Unit Test giả lập CancellationToken hoặc chuyển sang bước verify.
