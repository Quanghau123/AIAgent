---
name: ops-code-review-checklist
description: "Cẩm nang Code Review cấp cao cho .NET/C#: nhận diện 15 anti-patterns nguy hiểm, phân loại mức độ nghiêm trọng và kiểm chứng chất lượng code trước khi xuất xưởng."
---

# Senior Code Review Playbook

Skill này cung cấp quy trình và bộ tiêu chuẩn kiểm tra chất lượng mã nguồn chuyên sâu cho các dự án C# / .NET. Mục tiêu cốt lõi: **Ngăn chặn lỗi rò rỉ bộ nhớ, nghẽn tài nguyên, lỗ hổng bảo mật và phá vỡ kiến trúc trước khi code được bàn giao.**

---

## 1. Phân Loại Mức Độ Nghiêm Trọng (Severity Levels)

Mọi phát hiện khi review phải được gắn nhãn mức độ rõ ràng:

- **🔴 Critical**: Lỗ hổng bảo mật, lộ thông tin mật, mất mát dữ liệu, deadlock hoặc crash ứng dụng. Bắt buộc phải sửa trước khi merge.
- **🟠 High**: Lỗi logic nghiệp vụ, vi phạm kiến trúc tầng, lỗi N+1 query, rò rỉ kết nối DB, nuốt ngoại lệ âm thầm.
- **🟡 Medium**: Thiếu CancellationToken, mapping thủ công không nhất quán, thiếu index cho cột tìm kiếm thường xuyên.
- **🟢 Low / Nit**: Đặt tên biến chưa tối ưu, thiếu comment giải thích logic phức tạp, format code chưa chuẩn.

---

## 2. Bảng 15 Anti-Patterns C# / .NET Điển Hình (Kèm Code Trước vs Sau)

### 1. Sync-Over-Async (Tử huyệt gây ThreadPool Starvation)
- **Sai**: Dùng `.Result`, `.Wait()`, hoặc `.GetAwaiter().GetResult()` trên phương thức async.
- **Tại sao nguy hiểm**: Gây khóa cứng Thread của ASP.NET Core ThreadPool, dẫn tới sập server khi có tải cao.
```csharp
// ❌ SAI
var user = _userService.GetUserByIdAsync(id).Result;

// ✅ ĐÚNG
var user = await _userService.GetUserByIdAsync(id, cancellationToken);
```

---

### 2. N+1 Query & Vòng Lặp Truy Vấn Database
- **Sai**: Gọi phương thức Repository hoặc DbContext bên trong vòng lặp `foreach`.
- **Tại sao nguy hiểm**: Bắn hàng nghìn câu lệnh SQL riêng lẻ về database, làm nghẽn I/O và sập DB server.
```csharp
// ❌ SAI
foreach (var order in orders) {
    var items = await _itemRepo.GetByOrderIdAsync(order.Id);
}

// ✅ ĐÚNG: Gom truy vấn thành 1 câu duy nhất hoặc Include
var orderIds = orders.Select(o => o.Id).ToList();
var allItems = await _itemRepo.GetByOrderIdsAsync(orderIds, cancellationToken);
```

---

### 3. Thiếu AsNoTracking Cho Truy Vấn Chỉ Đọc (Read-Only Leak)
- **Sai**: Truy vấn danh sách dữ liệu để hiển thị hoặc tính toán nhưng không bật `AsNoTracking()`.
- **Tại sao nguy hiểm**: EF Core phải lưu snapshot của hàng nghìn thực thể vào ChangeTracker, gây lãng phí RAM nghiêm trọng.
```csharp
// ❌ SAI
var products = await _context.Products.Where(p => p.IsActive).ToListAsync();

// ✅ ĐÚNG
var products = await _context.Products.AsNoTracking().Where(p => p.IsActive).ToListAsync();
```

---

### 4. Tải Full Entity Thay Vì Dùng Projection (ProjectTo)
- **Sai**: Tải toàn bộ các cột của Entity vào RAM rồi mới dùng Mapper để map sang DTO.
- **Tại sao nguy hiểm**: Lãng phí băng thông DB và RAM khi bảng có 50 cột hoặc cột dữ liệu lớn (BLOB, Text).
```csharp
// ❌ SAI
var entities = await _context.Orders.Include(o => o.Items).ToListAsync();
var dtos = _mapper.Map<List<OrderDto>>(entities);

// ✅ ĐÚNG: Để SQL chỉ SELECT đúng các cột mà DTO cần
var dtos = await _context.Orders.ProjectTo<OrderDto>(_mapper.ConfigurationProvider)
                                .ToListAsync(cancellationToken);
```

---

### 5. Nuốt Ngoại Lệ Âm Thầm (Silent Exception Swallowing)
- **Sai**: Bắt exception chung chung rồi bỏ qua hoặc chỉ trả về null mà không log lại.
- **Tại sao nguy hiểm**: Lỗi production biến mất không dấu vết, lập trình viên không thể debug nguyên nhân gốc rễ.
```csharp
// ❌ SAI
try {
    await ProcessPaymentAsync();
} catch (Exception) {
    return false; // Nuốt trọn ngoại lệ
}

// ✅ ĐÚNG: Bắt đúng loại ngoại lệ hoặc log ngữ cảnh chi tiết
try {
    await ProcessPaymentAsync(cancellationToken);
} catch (PaymentGatewayException ex) {
    _logger.LogError(ex, "Thanh toán thất bại cho đơn hàng {OrderId}", orderId);
    throw;
}
```

---

### 6. Rò Rỉ DbContext Lifetime (Scoped Trong Singleton / BackgroundService)
- **Sai**: Inject trực tiếp `DbContext` (Scoped) vào Singleton hoặc `BackgroundService`.
- **Tại sao nguy hiểm**: `DbContext` không thread-safe, sẽ gây vỡ kết nối (`A second operation was started on this context`).
```csharp
// ❌ SAI: Inject DbContext trực tiếp vào BackgroundService
public class OrderWorker(MyDbContext context) : BackgroundService { ... }

// ✅ ĐÚNG: Tạo Service Scope riêng trong mỗi chu kỳ xử lý
public class OrderWorker(IServiceScopeFactory scopeFactory) : BackgroundService {
    protected override async Task ExecuteAsync(CancellationToken stoppingToken) {
        using var scope = scopeFactory.CreateScope();
        var context = scope.ServiceProvider.GetRequiredService<MyDbContext>();
        // Sử dụng context an toàn tại đây
    }
}
```

---

### 7. Bỏ Rơi CancellationToken (Resource Leak)
- **Sai**: Phương thức nhận `CancellationToken` nhưng không truyền tiếp xuống các hàm async bên dưới.
- **Tại sao nguy hiểm**: Khi client hủy request, server vẫn tiếp tục chạy các query DB nặng, lãng phí CPU và RAM.
```csharp
// ❌ SAI
public async Task<Order> GetOrderAsync(Guid id, CancellationToken ct) {
    return await _context.Orders.FirstOrDefaultAsync(x => x.Id == id); // Bỏ quên ct
}

// ✅ ĐÚNG
public async Task<Order> GetOrderAsync(Guid id, CancellationToken ct) {
    return await _context.Orders.FirstOrDefaultAsync(x => x.Id == id, ct);
}
```

---

### 8. Trả Về Danh Sách Không Phân Trang (Unbounded Query)
- **Sai**: Cung cấp API tìm kiếm/danh sách trả về toàn bộ dữ liệu mà không chặn kích thước trang tối đa (`MaxPageSize`).
```csharp
// ❌ SAI
public async Task<List<Product>> GetAllProductsAsync() => await _context.Products.ToListAsync();

// ✅ ĐÚNG: Luôn áp đặt phân trang có giới hạn trần
public async Task<PagedList<ProductDto>> GetProductsAsync(int page = 1, int pageSize = 20) {
    pageSize = Math.Clamp(pageSize, 1, 100); // Ngăn chặn pageSize = 1,000,000
    // Query phân trang...
}
```

---

### 9. Rò Rỉ Thông Tin Nhạy Cảm (Hardcoded Secrets & PII Logging)
- **Sai**: Ghi log thông tin thẻ, mật khẩu, JWT token hoặc hardcode chuỗi kết nối trong code.
- **Cách khắc phục**: Dùng `appsettings.json` kết hợp User Secrets hoặc Environment Variables. Kiểm tra mọi log để đảm bảo đã mask dữ liệu PII.

---

### 10. Đổi Format Response Tự Phát (Bẻ Gãy API Contract)
- **Sai**: Tự ý trả về một object JSON ngẫu nhiên không bọc qua chuẩn `ApiResponse<T>` mà dự án đã quy định.
- **Cách khắc phục**: Luôn tuân thủ Wrapper class của dự án để frontend không bị crash.

---

### 11. Lệch Hợp Đồng Ngoại Lệ Giữa Service & Middleware (Exception Mapping Gap $\rightarrow$ Lỗi HTTP 500)
- **Sai**: Controller khai báo `[ProducesResponseType(StatusCodes.Status404NotFound)]`, nhưng ở tầng Service lại `throw new CustomException(...)` (ngoại lệ chung không chứa HTTP StatusCode hoặc không được `ExceptionHandlerMiddleware` đăng ký).
- **Hậu quả tai hại**: Middleware không nhận diện được exception để map về 404/400 nên trả về **HTTP 500**. Lỗi này làm sập hợp đồng API với client và phá vỡ Swagger.
- **Cách khắc phục**: Kiểm tra `ExceptionHandlerMiddleware` của dự án để ném đúng kiểu exception chuyên biệt (ví dụ `HttpCustomException(StatusCodes.Status404NotFound, ...)`).

---

### 12. CommitTransaction Thiếu BeginTransaction (Npgsql / Connection State Crash)
- **Sai**: Thao tác cập nhật đơn lẻ qua Repository (vốn đã tự động `SaveChangesAsync`) nhưng lại tiện tay gọi thêm `await unitOfWork.CommitTransactionAsync()`.
- **Hậu quả tai hại**: Npgsql / Database connection vật lý lập tức ném lỗi `The connection does not have any active transactions`, gây lỗi HTTP 500 trên server dù unit test mock in-memory vẫn xanh.
- **Cách khắc phục**: Chỉ gọi `CommitTransactionAsync()` khi có `BeginTransactionAsync()` tường minh trong cùng scope.

---

### 13. Dùng `DateTime.Now` Thay Vì `DateTime.UtcNow` / `TimeProvider`
- **Sai**: Ghi nhận thời gian audit, thời hạn voucher, hoặc expire date bằng `DateTime.Now` (hoặc phụ thuộc múi giờ máy chủ cục bộ).
- **Hậu quả tai hại**: Gây lệch dữ liệu khi triển khai trên multi-region, container Docker (múi giờ UTC) so với database cục bộ; khiến unit test không thể mô phỏng hay freeze thời gian xác định.
- **Cách khắc phục**: Luôn dùng `DateTime.UtcNow` hoặc inject `TimeProvider` (.NET 8+) để dễ dàng mock trong unit test.

---

### 14. Rò Rỉ Bộ Nhớ Do Không Hủy Đăng Ký Event / CancellationTokenRegistration
- **Sai**: Đăng ký event handler dài hạn hoặc `cancellationToken.Register(...)` trên singleton service mà không bọc `using` hay hủy đăng ký (`-=`).
- **Hậu quả tai hại**: GC không thể thu hồi các instance ngắn hạn (scoped/transient) vì chúng bị tham chiếu giữ chặt bởi event publisher singleton, dẫn tới rò rỉ RAM (Memory Leak) kéo dài.
- **Cách khắc phục**: Luôn unregister event khi dispose hoặc bọc `using var reg = token.Register(...)`.

---

### 15. Cập Nhật Trực Tiếp Thiếu Optimistic Concurrency / Atomic CAS
- **Sai**: Đọc entity lên, trừ tồn kho/số dư trong C#, rồi gọi `SaveChangesAsync()` mà không có Concurrency Token (RowVersion / xmin) hay Atomic CAS SQL.
- **Hậu quả tai hại**: Khi 2 request đồng thời cùng đọc tồn kho = 1, cả 2 cùng tính toán còn 0 và lưu đè (Lost Update), dẫn đến bán âm kho hoặc thất thoát tài chính.
- **Cách khắc phục**: Dùng `[Timestamp]` / `IsRowVersion()` trong EF Core hoặc câu lệnh SQL nguyên tử `UPDATE Products SET Stock = Stock - @qty WHERE Id = @id AND Stock >= @qty`.

---

## 3. Kiểm Tra Chéo Diff (Claims Check & Deletion Check)

Trước khi chốt báo cáo review, luôn chạy 2 bước đối chiếu nhanh trên `git diff`:

- **Claims Check (Đối chiếu tuyên bố vs Code thật)**:
  - Mọi tuyên bố trong PR description, commit message, hoặc delivery report ("đã xử lý idempotency", "đã thêm test", "không đổi behavior") phải kiểm chứng trực tiếp trên code diff. Tuyên bố không có bằng chứng code $\rightarrow$ gắn **🟠 High**.
- **Deletion Check (Kiểm tra xóa nhầm logic cũ)**:
  - Rà các khối bị xóa (`-`) trong diff khi refactor hoặc dọn code. Xác nhận không làm rơi guard check (`if/throw`), permission attribute, `CancellationToken`, `AsNoTracking()`, hay audit trail đã có trước đó.

---

## 4. Quy Trình Review & Báo Cáo Chuẩn

Khi hoàn thành một lượt review, Agent xuất báo cáo theo mẫu sau:

```text
======================= CODE REVIEW REPORT =======================
Trạng Thái: [ĐẠT / CẦN SỬA / ĐẠT CÓ GHI CHÚ]

1. Danh Sách Lỗi Phát Hiện:
   - [🔴 Critical] [src/Services/PaymentService.cs:45]: Dùng .Result gây sync-over-async.
     -> Đề xuất: Đổi sang await và truyền CancellationToken.
   - [🟠 High] [src/Data/OrderRepository.cs:112]: Query bên trong vòng lặp foreach (N+1).
     -> Đề xuất: Đổi sang truy vấn gom bằng toán tử Contains.
   - [🟡 Medium] [src/Controllers/OrdersController.cs:28]: Thiếu MaxPageSize, có thể gây tràn RAM.
     -> Đề xuất: Thêm Math.Clamp(pageSize, 1, 50).

2. Đánh Giá Kiến Trúc & Tầng Phụ Thuộc:
   - Các class đặt đúng tầng (Domain không phụ thuộc Infrastructure).
   - Đã tái sử dụng thành công BaseAuditableEntity và ICurrentUserProvider.

3. Đánh Giá Unit Test:
   - Đã có test Invariant và Inversion guardrail. Test chạy độc lập và không phụ thuộc mock nội bộ.
==================================================================
```

## Done when:
- Toàn bộ thay đổi mã nguồn đã được rà soát theo 15 anti-patterns và không còn lỗi Critical hoặc High.

## Next step:
- Cập nhật tài liệu nghiệm thu (`flow-delivery-report`) hoặc chuyển sang phase tiếp theo.
