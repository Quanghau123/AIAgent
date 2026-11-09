# Kỹ thuật Diagnostic File Logging & Feature Flags trong Hệ thống Backend Phức tạp

Tài liệu này đúc kết phương pháp luận, kiến trúc và kỹ thuật triển khai hệ thống **Ghi log chẩn đoán chuyên sâu ra file (Diagnostic File Logging)** kết hợp **Cơ chế Cờ tính năng phân cấp (Hierarchical Feature Flags)**.

---

## 1. Vấn đề thực tế (Problem Statement)

Trong các hệ thống phân tán, xử lý thuật toán phức tạp (như xếp lịch tự động, giải thuật tối ưu hóa tài nguyên, tính toán quota / capacity theo thời gian thực):
1. **Console / Terminal Buffer bị tràn:** Một request đặt lịch hoặc rollback chuỗi vòng đời có thể chứa hàng chục scope, hàng trăm khung giờ và hàng nghìn slot. Nếu in toàn bộ ra Terminal, số dòng vượt quá giới hạn hiển thị (scrollback buffer limit), gây mất dấu vết quan trọng.
2. **Log bị cắt ngắn (Truncation):** Log format thông thường (Serilog Console / CloudWatch) thường cắt ngắn dữ liệu (`Take(10)...`, `... truncated`) để bảo vệ băng thông và kích thước hiển thị. Điều này khiến kỹ sư và AI Agent không đủ dữ liệu để tái hiện hoặc tìm nguyên nhân gốc (Root Cause).
3. **Ảnh hưởng hiệu năng & tràn đĩa (Disk Flooding):** Nếu ghi log chi tiết liên tục ở môi trường bình thường, đĩa cứng sẽ đầy nhanh chóng và I/O của ứng dụng bị suy giảm.
4. **Khó liên kết dữ liệu (Correlation):** Khi xuất hiện lỗi (ví dụ `NotEnoughCapacity`), log console chỉ báo lỗi chung mà không có snapshot trạng thái tài nguyên tại đúng miligiây xảy ra lỗi.

---

## 2. Kiến trúc giải pháp (Architecture & Design Pattern)

Mô hình thiết kế chuẩn gồm 3 thành phần cốt lõi:

```
[ HTTP Request / Background Worker ]
               │
               ▼
┌─────────────────────────────────────────────────────────────┐
│ 1. Feature Flag Gatekeeper (Hierarchical Settings)           │
│    - Kiểm tra: Master.Enabled && Category.Enabled && ...   │
│    - Nếu False: RETURN NGAY (0 CPU / 0 Memory Allocation)    │
└──────────────────────────────┬──────────────────────────────┘
                               │ (Nếu True)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. Context & Timing Harvester                                │
│    - Ambient TraceId (System.Diagnostics.Activity)          │
│    - Đo Duration bằng Stopwatch                             │
│    - Timestamp chuẩn hóa: UTC + Local Timezone Offset       │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. Deep Snapshot Formatter & Atomic File Writer              │
│    - Gom toàn bộ Request, Response, Exception, Sub-entities │
│    - KHÔNG truncate, định dạng bảng/cây dễ đọc              │
│    - Tự động dò Root Directory (chứa *.sln / app root)       │
│    - Lưu file độc lập theo Category: logs/diagnostics/...    │
└─────────────────────────────────────────────────────────────┘
```

---

## 3. Thiết kế Cấu hình Phân tầng (Hierarchical Feature Flags)

Cấu hình cho phép kiểm soát linh hoạt từ mức tổng thể đến từng API / tác vụ nhỏ mà không cần restart server (hỗ trợ `IOptionsMonitor` hoặc Reload on Change).

### 3.1. Cấu hình JSON (`logger.json`)

```json
{
  "DiagnosticLogging": {
    "Enabled": true,
    "LogDirectory": "logs/diagnostics",
    "Lifecycle": {
      "Enabled": true
    },
    "Booking": {
      "Enabled": true,
      "Create": true,
      "VerifySlots": true
    },
    "Inventory": {
      "Enabled": true,
      "Devices": true,
      "PlanningSnapshot": true
    }
  }
}
```

### 3.2. C# Settings Model với Hàm thẩm định nhanh (Fast-path Checks)

```csharp
namespace Infrastructure.Facades.Logging;

public class DiagnosticLoggingSettings
{
    public bool Enabled { get; set; } = true;
    public string LogDirectory { get; set; } = "logs/diagnostics";

    public DiagnosticCategorySettings Lifecycle { get; set; } = new();
    public DiagnosticBookingCategorySettings Booking { get; set; } = new();
    public DiagnosticInventoryCategorySettings Inventory { get; set; } = new();

    // Fast-path boolean methods
    public bool IsLifecycleEnabled() => Enabled && Lifecycle.Enabled;
    public bool IsCreateEnabled() => Enabled && Booking.Enabled && Booking.Create;
    public bool IsVerifySlotsEnabled() => Enabled && Booking.Enabled && Booking.VerifySlots;
    public bool IsInventoryDevicesEnabled() => Enabled && Inventory.Enabled && Inventory.Devices;
    public bool IsPlanningSnapshotEnabled() => Enabled && Inventory.Enabled && Inventory.PlanningSnapshot;
}

public class DiagnosticCategorySettings
{
    public bool Enabled { get; set; } = true;
}

public class DiagnosticBookingCategorySettings
{
    public bool Enabled { get; set; } = true;
    public bool Create { get; set; } = true;
    public bool VerifySlots { get; set; } = true;
}

public class DiagnosticInventoryCategorySettings
{
    public bool Enabled { get; set; } = true;
    public bool Devices { get; set; } = true;
    public bool PlanningSnapshot { get; set; } = true;
}
```

---

## 4. Công nghệ & Kỹ thuật cốt lõi trong `DiagnosticLogger`

### 4.1. Fast Return (Zero-Overhead khi Tắt Cờ)
Ở đầu mỗi phương thức log, việc đầu tiên là kiểm tra cờ. Nếu tắt, thoát hàm ngay lập tức:
```csharp
if (!IsVerifySlotsEnabled())
{
    return string.Empty;
}
```
*Lợi ích:* Tránh cấp phát chuỗi (`StringBuilder`), không serialize JSON, không tốn chu kỳ CPU khi hệ thống ở trạng thái production bình thường.

### 4.2. Tự động Định vị Thư mục Gốc Solution (Root Path Resolution)
Nếu chỉ dùng `Directory.GetCurrentDirectory()` hoặc relative path, file có thể bị ghi lạc vào `bin/Debug/net8.0/` rất khó mở. Kỹ thuật duyệt ngược cây thư mục tìm file `.sln` giúp file luôn nằm ở thư mục gốc của repo:

```csharp
private static string ResolveRootDirectory()
{
    if (cachedRootDirectory is not null) return cachedRootDirectory;

    string? current = AppContext.BaseDirectory;
    while (!string.IsNullOrEmpty(current))
    {
        if (File.Exists(Path.Combine(current, "MTCBooking.sln")))
        {
            cachedRootDirectory = current;
            return current;
        }
        DirectoryInfo? parent = Directory.GetParent(current);
        if (parent == null) break;
        current = parent.FullName;
    }

    cachedRootDirectory = Directory.GetCurrentDirectory();
    return cachedRootDirectory;
}
```

### 4.3. Đặt Tên File Khoa Học (Predictable & Sortable File Naming)
Quy tắc đặt tên file: `{Operation}_{Timestamp}_{EntityId/Kind}_{ShortTrace}.log`
Ví dụ:
- `Reject_20261014_105024_402_0c9fa91c.log`
- `Create_20261014_112005_120_Duration_a1b2c3d4.log`
- `PlanningSnapshot_20261014_112230_050_dev-id_20261014.log`

*Lợi ích:*
- Tự động sắp xếp theo thứ tự thời gian khi xem trên File Explorer / IDE.
- Phân biệt rõ loại hành động và thực thể mà không cần mở file.
- Gắn liền với `TraceId` để đối chiếu 1-1 với log trên Terminal.

### 4.4. Thread-Safe Atomic File Writing
Khi chạy đa luồng hoặc xử lý đồng thời (Concurrent Requests), cần đảm bảo việc tạo thư mục và ghi file không gây lỗi tranh chấp tài nguyên (race condition):
```csharp
private static readonly object WriteLock = new();

private static void WriteFile(string filePath, string content)
{
    lock (WriteLock)
    {
        File.WriteAllText(filePath, content, Encoding.UTF8);
    }
}
```

---

## 5. Mẫu Thiết kế Nội dung File Log (Log File Template)

Một file log hoàn chỉnh phục vụ debug sâu cần gồm 4 phần:
1. **Metadata Header:** Thời gian UTC & Local, thời gian thực thi (ms), TraceId, kết quả (Success / Failed / Reject Reason).
2. **Input / Request Breakdown:** Chi tiết tham số đầu vào, danh sách schedule, target frames.
3. **Internal State / Capacity Snapshot:** Trạng thái tài nguyên tại thời điểm đó (Locked slots, Available slots, Quota occupied).
4. **Outcome / Error Trace:** Kết quả phân bổ chi tiết (Additions, Updates, Movements) hoặc Full Exception Stack Trace nếu thất bại.

*Ví dụ cấu trúc một file log:*
```text
================================================================================
[CAMPAIGN CREATE DIAGNOSTIC LOG] Kind: Duration | Id: 4c640000-063d-6451-...
================================================================================
Started At (UTC):   2026-10-14T10:42:54.3793810+00:00
Started At (Local): 2026-10-14 17:42:54.379 +07:00
Execution Duration: 125.40 ms
TraceId:            0c9fa91cc9df2bf86bb673357a5f123e
Campaign Name:      Summer Promotion 2026
Run Range:          2026-10-14 to 2026-10-20
Status:             Approved
Outcome:            SUCCESS

--------------------------------------------------------------------------------
1. REQUEST SCHEDULES
--------------------------------------------------------------------------------
Schedule Count: 3
  - Date: 2026-10-14 | Device: dev-01 | FrameId: frame-01 | Spots: 7
  - Date: 2026-10-14 | Device: dev-01 | FrameId: frame-02 | Spots: 7
  - Date: 2026-10-15 | Device: dev-01 | FrameId: frame-01 | Spots: 7

--------------------------------------------------------------------------------
2. REALLOCATION OUTCOME
--------------------------------------------------------------------------------
Added Slots:             14
Updated Slots:           0
Total Movements:         0 (MovedIn: 0, MovedOut: 0)
Affected Campaigns:      1
================================================================================
END OF DIAGNOSTIC LOG
================================================================================
```

---

## 6. Cách Hook vào Business Code (Integration Pattern)

### 6.1. Thu thập Thời gian & Trace Context
Ở đầu phương thức service:
```csharp
DateTimeOffset startedAt = DateTimeOffset.UtcNow;
var stopwatch = System.Diagnostics.Stopwatch.StartNew();
string traceId = System.Diagnostics.Activity.Current?.TraceId.ToString() ?? string.Empty;
```

### 6.2. Hook lúc Thành công (Right before return)
```csharp
stopwatch.Stop();
string logPath = DiagnosticLogger.LogVerifySlots(
    request, response, startedAt, stopwatch.Elapsed, traceId, timezoneOffset);

if (!string.IsNullOrEmpty(logPath))
{
    // Báo 1 dòng duy nhất trên terminal để developer biết vị trí file đã tạo
    Log.Information("[VerifySlots] IsValid={IsValid}. Diagnostic details saved to: {LogPath}", response.IsValid, logPath);
}

return response;
```

### 6.3. Hook khi Thất bại (Inside catch blocks)
```csharp
catch (Exception ex)
{
    await repositoryWrapper.RollbackTransactionAsync(cancellationToken);
    stopwatch.Stop();
    
    // Ghi snapshot chẩn đoán kèm Exception trước khi re-throw
    string logPath = DiagnosticLogger.LogCampaignCreate(
        request, campaign, schedules, auditSummary, startedAt, stopwatch.Elapsed, traceId, timezoneOffset, ex);
        
    if (!string.IsNullOrEmpty(logPath))
    {
        Log.Warning("[CampaignCreate] Failed. Diagnostic details saved to: {LogPath}", logPath);
    }
    
    throw;
}
```

---

## 7. Quy trình Vận hành & Best Practices (Checklist)

1. **Mặc định khi Code / Deploy bình thường:**
   - Để `DiagnosticLogging:Enabled = false` trong file cấu hình Production (`appsettings.Production.json`).
   - Đảm bảo hệ thống vận hành với tốc độ tối đa, không tốn I/O ghi đĩa.
2. **Khi phát hiện Bug hoặc Cần điều tra dữ liệu:**
   - Bật cờ tổng `Enabled: true` và chỉ bật đúng phân hệ cần bắt bug (ví dụ `Booking:Create: true` hoặc `Lifecycle:Enabled: true`).
   - Tái hiện lỗi qua API hoặc Automation Test.
   - Nhìn Terminal để lấy đường dẫn file log và mở trực tiếp kiểm tra.
3. **Sau khi điều tra xong:**
   - Tắt lại cờ tính năng để đưa hệ thống về trạng thái nhẹ nhất.
   - Định kỳ dọn dẹp hoặc cấu hình Retention Policy cho thư mục `logs/diagnostics/`.
