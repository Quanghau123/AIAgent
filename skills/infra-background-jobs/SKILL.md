---
name: infra-background-jobs
description: "Cẩm nang xây dựng Background Jobs và Workers chuẩn sản xuất: quản lý scope an toàn, sử dụng PeriodicTimer, Channel queue, Dual-Bound lock protection và phân định vai trò Node."
---

# Production Background Jobs & Workers Playbook

Skill này cung cấp các kiến trúc chuẩn để thực thi tác vụ chạy ngầm trong .NET/C#. Mục tiêu cốt lõi: **Xử lý bất đồng bộ mượt mà, quản lý Service Scope chuẩn xác, không rò rỉ bộ nhớ, phòng chống nghẽn tắc hàng đợi và vận hành an toàn trên hệ thống Multi-Node.**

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

## 4. Bài Học Thực Chiến: True Bulk Over Sequential N+1 Loops

### Tử huyệt từ Production:
Khi xử lý lô Outbox, lặp tuần tự gọi network là nguyên nhân cốt lõi gây nghẽn tắc hàng đợi. Mỗi dòng tốn thêm roundtrip DB và API đối tác. Khi downstream bị chậm, lô 300 dòng ngốn hàng chục phút và làm trôi Distributed Lock (30 phút), dẫn đến các node khác chạy chồng lên nhau.

### Quy tắc xử lý chuẩn:
1. **Ưu tiên True Bulk ở tầng mạng**:
   - Gom toàn bộ 300 bản ghi thành **1 HTTP request duy nhất** sử dụng Bulk API (như `_bulk` NDJSON trong Elasticsearch hoặc `BulkUpdate` trong DB).
   - Thời gian thực thi giảm từ hàng trăm giây xuống dưới 1 giây.
2. **Dual-Bound Protection (Lớp bảo vệ thứ cấp khi bắt buộc phải lặp tuần tự)**:
   Nếu bắt buộc phải lặp từng phần tử do API đối tác không hỗ trợ bulk, bắt buộc áp dụng 2 chốt chặn:

```csharp
TimeSpan requestTimeout = TimeSpan.FromSeconds(30); // Cắt riêng trần cho từng item
TimeSpan runBudget = TimeSpan.FromSeconds(600);      // Ngân sách tối đa của cả lượt chạy
long startedTimestamp = Stopwatch.GetTimestamp();

foreach (var item in batchItems)
{
    // Chốt 1: Kiểm tra ngân sách ở ĐẦU vòng lặp để item đang chạy luôn hoàn tất
    // và lệnh SaveChangesAsync cuối lô luôn được thực thi trước khi mất Lock phân tán
    if (Stopwatch.GetElapsedTime(startedTimestamp) >= runBudget)
    {
        logger.LogWarning("Đã hết ngân sách thời gian lượt chạy ({Budget}s), nhường lượt sau", runBudget.TotalSeconds);
        break;
    }

    // Chốt 2: Timeout từng item bằng Linked CancellationTokenSource riêng
    using var itemCts = CancellationTokenSource.CreateLinkedTokenSource(cancellationToken);
    itemCts.CancelAfter(requestTimeout);

    try
    {
        await ProcessSingleItemAsync(item, itemCts.Token);
        item.MarkSuccess();
    }
    catch (Exception ex) when (!cancellationToken.IsCancellationRequested)
    {
        if (itemCts.IsCancellationRequested)
        {
            // Downstream bị treo quá 30s: Đánh dấu retry cho item này và NGẮT LƯỢT NGAY
            item.MarkFailed($"Timeout sau {requestTimeout.TotalSeconds}s");
            break;
        }
        item.MarkFailed(ex.Message);
    }
}

await dbContext.SaveChangesAsync(cancellationToken);
```

---

## 5. Kiến Trúc Multi-Node & Phân Chia Vai Trò Nút Chạy

Khi triển khai nhiều node server sau Load Balancer:

### 5.1. Phân định vai trò bằng Enum (Numbered from 1):
```csharp
public enum RuntimeNodeRole
{
    Api = 1,
    JobWorker = 2,
    MqttWorker = 3,
    RefreshTokenWorker = 4,
    DatabaseInitializer = 5
}
```
*Lưu ý: Bắt buộc đánh số từ 1, không để giá trị 0 làm member hợp lệ để tránh cấu hình lỗi tự bind ngầm.*

### 5.2. Tách biệt Client/Storage Registration và Server Registration:
- Mọi node đều đăng ký Client/Storage của Job Scheduler (để bất kỳ node API nào cũng có thể enqueue job).
- Chỉ node mang vai trò `JobWorker` mới gọi kích hoạt Processing Server (`AddHangfireServer()`).

### 5.3. Cảnh báo SPOF và Định hướng High Availability (HA):
- **Cạm bẫy cấu hình tĩnh (`.env`)**: Gán cứng vai trò `JobWorker` cho 1 máy chủ duy nhất sẽ biến máy đó thành **Single Point of Failure (SPOF)**. Khi máy đó sập, toàn bộ background processing ngừng trệ.
- **Giải pháp HA bền vững**: Triển khai cơ chế **Bầu trưởng nhóm động (Dynamic Leader Election)** qua Redis Distributed Lock có heartbeat hoặc Database Advisory Lock. Mọi node đều có mã nguồn worker, khi Leader chết, node khác tự động thăng cấp thành Leader.

### 5.4. Phân lập Cụm Online vs Offline (Edge):
- Cụm Offline (quầy sự kiện) vẫn cần `JobWorker` để chạy các job index nội bộ (như Elasticsearch Outbox).
- Khi ở chế độ `Offline`, các job gọi đối tác bên ngoài (ERP, CRM) phải được dọn dẹp bằng `RecurringJob.RemoveIfExists(...)` để tránh gửi đúp dữ liệu hoặc cộng thưởng hai lần.

---

## 6. Chống Queue Starvation Khi Polling Batch

Khi background worker quét bảng database để xử lý batch các bản ghi Pending, việc chỉ sắp xếp theo `.OrderBy(x => x.CreatedAt)` là lỗi nghiêm trọng.
Nếu một bản ghi bị lỗi lặp đi lặp lại, nó luôn có `CreatedAt` cũ nhất nên luôn nằm đầu batch.
Hậu quả là hàng đợi bị chặn đứng (Head-of-Line Blocking), các bản ghi hợp lệ phía sau không bao giờ được chạy.

### Chiến lược Polling 3 Tầng Chuẩn:
```csharp
var pendingItems = await context.OutboxMessages
    .Where(x => x.Status == OutboxStatus.Pending
             && x.RetryCount < MaxRetryLimit
             && (x.NextAttemptAt == null || x.NextAttemptAt <= DateTime.UtcNow))
    // Ưu tiên bản ghi mới chưa từng thử; bản ghi vừa thất bại bị đẩy xuống cuối
    .OrderBy(x => x.LastAttemptAt.HasValue)
    .ThenBy(x => x.LastAttemptAt)
    .ThenBy(x => x.CreatedAt)
    .Take(batchSize)
    .ToListAsync(ct);
```

---

## 7. Xử Lý Poison Message & Bẫy Thất Bại

Khi một message bị lỗi:
1. **Exponential Backoff:** Giãn cách thời gian thử lại (`NextAttemptAt = DateTime.UtcNow.AddMinutes(Math.Pow(2, retryCount))`).
2. **Không loại bỏ vội lỗi HTTP 400 từ đối tác:** HTTP 400 thường do dữ liệu phụ thuộc ở hệ thống đích chưa kịp đồng bộ sang. Hãy lên lịch retry trước khi đánh dấu thất bại.
3. **Dead-Letter Queue (DLQ):** Khi vượt quá số lần retry tối đa, chuyển sang trạng thái `Failed`/`DeadLetter` kèm nguyên văn `LastError` để dashboard theo dõi.
4. **Cảnh báo (Alerting):** Ghi log ở mức `LogLevel.Error` để đội vận hành can thiệp thủ công.

---

## 8. Checklist Tự Kiểm Tra Trước Khi Triển Khai

- [ ] Worker có inject nhầm Scoped Service vào Constructor không?
- [ ] Vòng lặp `while` có kiểm tra `stoppingToken.IsCancellationRequested` không?
- [ ] Khối `try-catch` có bao bọc logic thực thi bên trong vòng lặp để tránh chết Worker không?
- [ ] Tác vụ định kỳ có cơ chế chống chạy đè lên nhau (Mutex hoặc Distributed Lock) không?
- [ ] Xử lý lô có ưu tiên Bulk network API thay vì vòng lặp N+1 không?
- [ ] Khi lặp tuần tự, có áp dụng Dual-Bound Protection (Linked CancellationTokenSource + Run Budget) không?
- [ ] Khi server nhận lệnh tắt (`SIGTERM`), worker có kết thúc êm đẹp không?

---

## Done when:
- Mã nguồn Worker hoặc Background Job tuân thủ đầy đủ quản lý Service Scope và graceful shutdown.
- Các background worker tuân thủ nguyên tắc True Bulk ở tầng mạng, loại bỏ nguy cơ nghẽn tắc tuần tự N+1.
- Áp dụng đầy đủ Dual-Bound Protection khi lặp tuần tự để bảo vệ Distributed Lock của hệ thống.
- Kiến trúc Multi-Node phân tách rành mạch vai trò và có chiến lược loại bỏ điểm chết đơn lẻ (SPOF).

## Next step:
- Kiểm tra tính ổn định qua Unit Test giả lập CancellationToken hoặc chuyển sang bước verify.
