---
name: code-clean-pragmatic
description: "Tiêu chuẩn viết code thực dụng, trong sáng, dễ đọc và dễ review. Hướng dẫn triệt tiêu try-catch lồng nhau, dẹp bỏ if-else và ghi chú tiếng Anh tối đa 4 dòng."
---

# Code Clean Pragmatic (Chuẩn Viết Code Trong Sáng & Thực Dụng)

Skill này là **chuẩn mực viết code bắt buộc toàn cục** cho mọi tác vụ phát triển, sửa lỗi hoặc tái cấu trúc trong AIAgent. Mục tiêu cốt lõi: **Người mới đọc hiểu ngay luồng chạy trong 60 giây, tuân thủ SOLID thực tế, dễ review, triệt tiêu code cẩu thả và bảo vệ luồng nghiệp vụ.**

---

## 1. Tiêu Chuẩn Ghi Chú Tiếng Anh Đầu Hàm & Logic Trọng Yếu (Max 4 Lines)

Mọi phương thức công khai hoặc các khối tính toán logic trọng yếu **bắt buộc có khối ghi chú bằng tiếng Anh**. Khối ghi chú phải tuân thủ nghiêm ngặt quy tắc **tối đa 4 dòng** (≤ 4 lines) với 3 thành phần cốt lõi:

1. **Purpose**: Phương thức giải quyết bài toán nghiệp vụ gì.
2. **Formula / Logic**: Công thức tính toán, quy tắc trạng thái hoặc thuật toán.
3. **Warning / Invariant**: Cảnh báo bất biến hoặc điều kiện tiên quyết để người sau không sửa nhầm làm vỡ luồng hệ thống.

```csharp
/// <summary>
/// Calculates net payable amount after applying percentage discounts and quota caps.
/// Formula: Clamp(RawTotal * (1 - DiscountRate), MinOrderFloor, MaxTransactionLimit).
/// Warning: Do not mutate original CartItem prices; quota must be pre-reserved before calling.
/// </summary>
public decimal CalculateNetPayable(Cart cart, decimal discountRate)
{
    // ...
}
```

Với các đoạn code nghiệp vụ phức tạp bên trong hàm, dùng comment ngắn gọn tối đa 2-3 dòng:

```csharp
// INVARIANT: Sequence number must strictly increment to prevent out-of-order ledger drift.
// Formula: NextSeq = LastCommittedSeq + 1. Rollback whole batch if gap detected.
```

---

## 2. Triệt Tiêu "Try-Catch Lồng Nhau" & Nuốt Lỗi (Nested Try-Catch Hell)

### Cạm bẫy cẩu thả:
Lồng 2–3 tầng `try-catch` liên tiếp, nuốt lỗi trong im lặng (`catch { }`) hoặc dùng `throw ex;` làm xóa sạch stack trace gốc.

### Quy chuẩn xử lý:
1. **Để Exception nổi tự nhiên (Bubble Up) về Global Middleware**:
   - Tầng Web API luôn có Middleware xử lý ngoại lệ tập trung. Tầng Service/Domain không bọc `try-catch` chỉ để ghi log rồi ném lại.
2. **Chỉ dùng `try-catch` ở 2 trường hợp hợp lệ**:
   - Khi có **Phương án thay thế cụ thể (Fallback)**: ví dụ đọc cache Redis lỗi thì fallback xuống Database.
   - Khi cần **Dọn dẹp / Hoàn tác tài nguyên (Rollback / Cleanup)**: ví dụ bắt lỗi để gọi `transaction.RollbackAsync()` hoặc giải phóng lock phân tán.
3. **Luôn rethrow bằng `throw;` trần**:
   - Tuyệt đối không dùng `throw ex;` vì sẽ cắt đứt dòng code gây lỗi ban đầu.
4. **Không dùng Exception để điều khiển luồng (Control Flow)**:
   - Dùng `int.TryParse` thay vì bắt `FormatException`.
   - Dùng Result Pattern (`Result<T>`) cho các tình huống nghiệp vụ thông thường (ví dụ: số dư không đủ, mã voucher hết hạn).

```csharp
// ✅ ĐÚNG: Tinh gọn, chỉ bắt lỗi khi cần rollback giao dịch
await unitOfWork.BeginTransactionAsync(ct);
try
{
    await DeductBalanceAsync(account, amount, ct);
    await RecordAuditLogAsync(account.Id, amount, ct);
    await unitOfWork.CommitTransactionAsync(ct);
}
catch
{
    await unitOfWork.RollbackTransactionAsync(ct);
    throw; // Giữ nguyên 100% stack trace gốc
}
```

---

## 3. Dẹp Bỏ "Kim Tự Tháp if-else" (Guard Clauses & Return Early)

### Cạm bẫy cẩu thả:
Lồng 4–5 tầng `if` kéo thụt lề ra giữa màn hình (Pyramid of Doom), khiến người đọc phải nhớ toàn bộ ngữ cảnh điều kiện trước khi tới logic thật.

### Quy chuẩn xử lý:
- **Đảo ngược điều kiện và thoát sớm (Return Early / Guard Clauses)**: Đẩy toàn bộ kiểm tra hợp lệ, null check, và quyền hạn lên 5–10 dòng đầu hàm.
- **Luồng chính (Happy Path) chạy thẳng tắp (Linear & Flat)**: Thẳng hàng ở lề trái, không lùi tab nào.

```csharp
// ✅ ĐÚNG: Flat & Linear — người mới đọc lướt qua là hiểu ngay
public async Task<Result<OrderResponse>> PlaceOrderAsync(CreateOrderRequest req, CancellationToken ct)
{
    if (req is null) return Result.Failure<OrderResponse>("Yêu cầu rỗng");
    if (!req.Items.Any()) return Result.Failure<OrderResponse>("Giỏ hàng rỗng");
    
    var customer = await customerRepo.FindByIdAsync(req.CustomerId, ct);
    if (customer is null || !customer.IsActive) return Result.Failure<OrderResponse>("Khách hàng không hợp lệ");

    var isStockAvailable = await stockService.CheckAvailabilityAsync(req.Items, ct);
    if (!isStockAvailable) return Result.Failure<OrderResponse>("Hết hàng trong kho");

    // Happy Path: Dòng chảy chính nằm độc lập, mạch lạc
    var order = Order.Create(customer, req.Items);
    await orderRepo.AddAsync(order, ct);
    return Result.Success(mapper.Map<OrderResponse>(order));
}
```

---

## 4. Triệt Tiêu Các "Bẫy Code Bẩn" Do AI Sinh Ra (AI-Specific Smells)

Khi trợ lý AI tham gia lập trình, AI thường mắc các tật xấu sau nếu không bị ràng buộc:

1. **Bệnh viết thêm thay vì tái sử dụng (Add-Over-Refactor)**:
   - *Tác hại*: AI tự chế hàm helper mới thay vì kiểm tra hàm có sẵn, làm phình to code.
   - *Ràng buộc*: Trước khi viết helper/service mới, bắt buộc dùng Grep/LSP tìm trong repo. Luôn ưu tiên tái sử dụng hoặc mở rộng class sẵn có.
2. **Phòng thủ hoang tưởng (Defensive Overkill)**:
   - *Tác hại*: Lặp lại `if (x != null)` ở 4-5 tầng hàm nội bộ dù biến đã được lọc sạch từ đầu.
   - *Ràng buộc*: Chỉ validate nghiêm ngặt ở **Ranh giới cửa ngõ (Input Gate)**. Các tầng nội bộ tin tưởng model đã hợp lệ.
3. **Bệnh comment vẹt (Echo Comments)**:
   - *Tác hại*: Sinh comment dịch cú pháp hiển nhiên (`// Gán id`, `// Return list`), gây nhiễu màn hình.
   - *Ràng buộc*: Cấm comment mô tả cú pháp. Chỉ giải thích lý do nghiệp vụ (Why, not What).
4. **Tuần tự hóa Async ngây thơ (Sequential Async Chaining)**:
   - *Tác hại*: Gặp 3 tác vụ I/O độc lập nhưng `await` lần lượt từng dòng, làm tăng gấp 3 lần thời gian phản hồi API.
   - *Ràng buộc*: Khi các tác vụ I/O không phụ thuộc dữ liệu của nhau, gom chạy song song bằng `Task.WhenAll(...)`.
5. **Bệnh ôm việc của Frontend (Presentation Overreach)**:
   - *Tác hại*: AI tự format tiền tệ, ngày giờ, sinh màu CSS, tính toán cờ giao diện (`isButtonDisabled`, `tooltipText`). Việc này làm phình to JSON payload, tốn CPU chuỗi trên server và buộc BE phải JOIN thêm bảng metadata.
   - *Ràng buộc*: BE chỉ trả dữ liệu thô (raw numbers, ISO timestamps, enums) và `ErrorCode` chuẩn. Việc format, màu sắc, i18n và view state thuộc về Frontend.

> **Phanh an toàn khi thi công (Read-Before-Edit & Loop Breaker):**
> - **Read-Before-Edit**: Cấm `edit_file`/`write_file` trên file có sẵn khi chưa `read_file` vùng code liên quan trong phiên hiện tại (tránh sửa mù, viết trùng hoặc lệch convention).
> - **Loop Breaker**: Nếu cùng một lỗi build hoặc test fail lặp lại `>= 3` lần liên tiếp, bắt buộc DỪNG thử mù, đọc lại log/nguyên nhân gốc và đổi hướng tiếp cận hoặc hỏi user.

---

## 5. Triệt Tiêu Các Thói Quen Cẩu Thả Của Con Người (Human Anti-Patterns)

| Thói quen cẩu thả | Hậu quả tai hại | Quy chuẩn xử lý bắt buộc |
|---|---|---|
| **Tham số cờ mù mờ (`Do(data, true, false)`)** | Người review không hiểu các cờ boolean là gì | Tách hàm hoặc dùng `Options Object` / `Enum` rõ nghĩa truyền qua Named Arguments. |
| **Đột biến trạng thái ngầm (Side Effects)** | Thay đổi ngầm giá trị của đối tượng truyền vào | Hàm thuần túy (Pure function): Chỉ nhận dữ liệu đầu vào và trả về đối tượng kết quả mới. |
| **Biến tắt vô nghĩa (`temp`, `data2`, `x1`)** | Ép người đọc phải tự giải mã bí danh | Đặt tên theo domain nghiệp vụ: `activeSubscriptions`, `eligibleCustomerCount`. |
| **Giữ code chết trong comment (Zombie Code)** | Làm rối kết quả tìm kiếm và gây hoang mang | Xóa thẳng tay mọi dòng code chết. Lịch sử Git luôn lưu trữ vĩnh viễn. |
| **Magic Numbers & Magic Strings** | Rải rác số hoặc chuỗi trần trong mã nguồn | Đưa toàn bộ trạng thái, phân quyền, hằng số vào Enum hoặc class Constants tập trung. |
| **Ép kiểu rỗng cẩu thả (`obj!.Prop!`)** | Che mắt compiler nhưng crash thật ở runtime | Validate từ cửa ngõ (FluentValidation) hoặc dùng pattern matching (`is not null`). |
| **Sync-over-Async (`.Result`, `.Wait()`)** | Gây nghẽn ThreadPool và treo ứng dụng | Async toàn phần (`await`) và luôn forward `CancellationToken`. |

---

## 6. Cân Bằng Giữa Clean Code Và Hiệu Năng Thực Tế (Pragmatic Performance)

Tránh rơi vào bệnh "sùng bái Clean Code sách vở" gây hại hiệu năng:

1. **Chống xé vụn hàm quá mức (Anti Micro-Function Hell)**:
   - Không xé một logic 30 dòng thành 8 hàm nhỏ 1-2 dòng rải rác.
   - Một khối logic từ 20–40 dòng chạy thẳng (Linear Flow) dễ đọc và ít overhead hơn nhiều hàm bị xé vụn.
2. **Quy tắc YAGNI Interface (Anti Interface Bloat)**:
   - Không sinh interface 1:1 cho các Service nội bộ chỉ có đúng một class duy nhất và không bao giờ thay thế.
   - Chỉ tạo Interface cho: Tầng I/O, Database, Third-Party API, hoặc khi có từ 2 implementation thực tế trở lên.
3. **Chống lạm dụng DTO trong cùng module (Anti Over-DTO Mapping)**:
   - Trong nội bộ một module con, không tạo 4 DTO giống hệt nhau qua các tầng trung gian. Tái sử dụng model nội bộ để tránh lãng phí RAM cấp phát bộ nhớ.
4. **Bảo vệ hiệu năng vòng lặp tải cao (Zero-Alloc Hotpath)**:
   - Ở các worker xử lý nền hàng loạt triệu bản ghi, tránh chuỗi LINQ `.Where().Select().ToList()` lồng nhau.
   - Ưu tiên vòng lặp `for` truyền thống hoặc `ReadOnlySpan<T>` để giảm áp lực Garbage Collector (GC).
5. **Xử lý dữ liệu tính toán (Derived/Computed Data: Realtime vs Persist)**:
   - **Tính Realtime**: Khi chỉ hiển thị UI hoặc phụ thuộc thời gian thực (`Age`, `IsExpired`), tính tại Projection `Select` DTO. Không tự ý thêm cột rác làm bẩn schema DB.
   - **Lưu Cứng (Persist)**: Bắt buộc lưu khi cần Filter/Sort trên DB, hoặc khi cần bảo toàn lịch sử bất biến (giá hóa đơn, thuế tại thời điểm mua), hoặc chi phí tính toán quá nặng.

---

## 7. 9 Điều Răn Bắt Buộc Khi Viết Code (The 9 Pragmatic Invariants)

1. **Header 4 Dòng**: Tiếng Anh súc tích (Purpose, Formula, Warning) ở đầu hàm và khối tính toán nhạy cảm.
2. **Luồng Phẳng (Flat Flow)**: Guard Clauses thoát sớm ở 5 dòng đầu; không thụt lề `if-else` quá 2 cấp.
3. **Triệt Tiêu Try-Catch Hell**: Để exception nổi tự nhiên về Middleware; chỉ bắt khi có fallback hoặc rollback.
4. **Cấm Boolean Flags**: Không truyền `flag = true/false` mù mờ; dùng Options Object hoặc Enum rõ nghĩa.
5. **Hàm Thuần Túy (Pure Functions)**: Không thay đổi ngầm dữ liệu truyền vào (No side-effect mutations).
6. **YAGNI Interface**: Không tạo interface rác 1:1 cho các class nội bộ không bao giờ đổi.
7. **Search Trước Khi Viết**: Không viết lại hàm helper mà thư viện chuẩn hoặc dự án đã có sẵn.
8. **Bảo Vệ Hiệu Năng Vòng Lặp & Schema**: Không dùng LINQ cấp phát bừa bãi trên hotpath; không thêm cột tính toán vào DB nếu không cần filter hay audit.
9. **Ranh Giới Backend & Frontend**: BE chỉ trả dữ liệu thô và bất biến nghiệp vụ; cấm làm thay việc format, view-state hay render giao diện của FE.

---

## 8. Reviewability Scorecard (Checklist 60 Giây Cho Người Mới)

Trước khi gửi pull request hoặc bàn giao mã nguồn, tự chấm điểm theo 6 tiêu chí:

- [ ] **Tiêu chuẩn 60 giây**: Người mới gia nhập dự án có hiểu hàm này làm gì trong vòng 1 phút không?
- [ ] **Ghi chú 4 dòng**: Đầu hàm có ghi chú tiếng Anh tóm tắt mục đích, công thức và cảnh báo luồng không?
- [ ] **Mặt phẳng lề trái**: Hàm có thoát sớm bằng Guard Clauses và không bị thụt lề `if-else` quá 2 cấp không?
- [ ] **Xử lý ngoại lệ trong sạch**: Đã loại bỏ hoàn toàn các khối `try-catch` lồng nhau và không nuốt lỗi không?
- [ ] **Ranh giới BE/FE**: DTO và Service chỉ trả dữ liệu thô, không ôm việc format ngày/tiền hay cờ view-state của FE không?
- [ ] **Dấu chân gọn gàng (Minimal Diff Footprint)**: Không sinh thêm các file interface hay tầng trung gian vô ích không?

---

## Done when:
- Mọi mã nguồn được viết hoặc sửa đổi đều tuân thủ 9 Điều Răn Viết Code Thực Dụng (The 9 Pragmatic Invariants).
- Triệt tiêu hoàn toàn các bẫy code bẩn của AI (Add-over-refactor, defensive overkill, echo comments, sequential async, presentation overreach).
- Loại bỏ toàn bộ thói quen cẩu thả (nested try-catch, boolean flags, side-effect mutations, zombie code, sync-over-async).
- Giữ vững hiệu năng hệ thống, không xé vụn hàm cực đoan và không cấp phát bộ nhớ bừa bãi trên hotpath.

## Next step:
- Tự rà soát mã nguồn theo Reviewability Scorecard trước khi gửi pull request hoặc chuyển sang bước verify.
