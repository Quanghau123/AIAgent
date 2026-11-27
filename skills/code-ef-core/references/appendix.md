# Phụ lục EF Core (JOIN Hell & B-Tree Optimization)

> Phụ lục tách ra từ `skills/code-ef-core/SKILL.md` để phần thân `SKILL.md` nằm gọn dưới ngưỡng 24.000 byte của Antigravity. Nội dung giữ nguyên.

## Phòng Chống "JOIN Hell" & Tối Ưu B-Tree Trong EF Core

Khi thiết kế Entity và quan hệ trong EF Core cho các hệ thống chịu tải cao:

### 1. Tránh Clustered Index Phân Mảnh (UUIDv7 vs Random Guid)
- **Cạm bẫy**: Dùng `Guid.NewGuid()` sinh UUID v4 ngẫu nhiên làm Clustered Primary Key. Mỗi bản ghi chèn mới nhảy vào vị trí ngẫu nhiên giữa trang B-Tree, gây hiện tượng **Page Splits liên tục**, làm phình to dung lượng ổ đĩa gấp 3-4 lần và nghẽn IOPS ghi.
- **Quy chuẩn**: Sử dụng **UUIDv7 (Time-ordered)** hoặc `BIGINT IDENTITY` để bản ghi luôn được chèn tuần tự vào cuối trang B-Tree.

### 2. Triệt Tiêu Cartesian Product Khi Truy Vấn Quan Hệ
- **Cạm bẫy**: Nối 3-4 `Include(...)` cho các collection con trong một câu lệnh query, khiến database nhân chéo số dòng trả về hàng chục lần.
- **Quy chuẩn**: 
  - Chỉ dùng `ProjectTo<TResponse>` để database tự tối ưu câu lệnh `SELECT`.
  - Nếu bắt buộc load tracking nhiều collection con, dùng `.AsSplitQuery()` để tách thành các câu lệnh riêng biệt an toàn.

### 3. Quy Tắc Lưu Trữ Audit Snapshot
- Với các thực thể giao dịch (Đơn hàng, Hóa đơn, Giao dịch đổi điểm):
  - Khai báo các trường snapshot (`PriceSnapshot`, `RewardTitleSnapshot`, `PointsSpent`) trực tiếp trên Entity.
  - Tuyệt đối không query động ngược lại bảng Catalog hiện tại để lấy giá khi xuất lịch sử giao dịch.

### 4. Xử Lý Đột Biến Tập Lớn (Bulk Mutation: Set-Based Over Tracking)

#### Cạm bẫy Change Tracker N+1:
Dùng `RemoveRange` hoặc `UpdateRange` nạp hàng nghìn dòng vào Change Tracker khiến EF Core phát sinh hàng nghìn câu SQL đơn lẻ, làm nghẽn mạng và timeout (ví dụ: xóa 14.000 dòng mất hơn 100 giây thay vì 200 mili-giây).

```csharp
// ❌ SAI: Change Tracker nạp toàn bộ vào RAM, sinh N câu lệnh DELETE đơn lẻ
var staleItems = await dbContext.Schedules
    .Where(x => x.CampaignId == campaignId && x.AirDate < cutoffDate)
    .ToListAsync(ct);
dbContext.Schedules.RemoveRange(staleItems); // Gây nghẽn Change Tracker
await dbContext.SaveChangesAsync(ct);       // Bão SQL DELETE từng dòng
```

#### Quy chuẩn xử lý chuẩn mực:
- **ExecuteDeleteAsync / ExecuteUpdateAsync (EF Core 7+)**: Database Engine tự thực thi tập hợp (Set-Based) trong đúng 1 lệnh SQL duy nhất, không nạp đối tượng vào RAM:

```csharp
// ✅ ĐÚNG: Set-Based DELETE trong đúng 1 lệnh SQL, thực thi tức thì
await dbContext.Schedules
    .Where(x => x.CampaignId == campaignId && x.AirDate < cutoffDate)
    .ExecuteDeleteAsync(ct);

// ✅ ĐÚNG: Set-Based UPDATE hàng loạt không thông qua Change Tracker
await dbContext.Schedules
    .Where(x => x.CampaignId == campaignId && x.Status == ScheduleStatus.Draft)
    .ExecuteUpdateAsync(setter => setter
        .SetProperty(x => x.Status, ScheduleStatus.Canceled)
        .SetProperty(x => x.UpdatedAt, DateTime.UtcNow), ct);
```

#### Phân tách theo lô tuần tự (Sequential Chunking / Batching):
Khi cần truy vấn hoặc cập nhật tập tham số lớn (vượt ngưỡng hàng nghìn ID), cấm nhét toàn bộ vào một mệnh đề `Contains` duy nhất vì sẽ làm tràn parameter buffer hoặc gây command timeout. Chia thành các lô nhỏ tuần tự (ví dụ: `128` phần tử mỗi lô):

```csharp
// ✅ ĐÚNG: Chunking tuần tự để bảo vệ kết nối Database
foreach (var batchIds in targetIds.Chunk(128))
{
    await dbContext.Schedules
        .Where(x => batchIds.Contains(x.Id))
        .ExecuteUpdateAsync(s => s.SetProperty(x => x.IsActive, false), ct);
}
```

---
