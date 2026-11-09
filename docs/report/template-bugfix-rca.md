# Template: Báo Cáo Sửa Lỗi Tinh Gọn (Bugfix RCA Note)

Template này dùng cho **Nhánh 3: Sửa lỗi (Bugfix / Defect Repair)**. Mục tiêu: **Ghi nhận nguyên nhân gốc rễ và bằng chứng vá lỗi tối thiểu trong 3 dòng.**

---

## 1. Thông Tin Sự Cố

- **Mã lỗi / Ticket**: `<BUG-ID hoặc N/A>`
- **Module bị lỗi**: `<Tên module>`
- **Ngày khắc phục**: `YYYY-MM-DD`
- **Mức độ nghiêm trọng**: 🔴 Blocker | 🟠 Major | 🟡 Minor

---

## 2. Tái Hiện Lỗi (Reproduction Evidence)

- **Bài Unit Test tái hiện (Red Test)**:
  - Tên test: `OrderServiceTests.Checkout_WhenCouponExpired_ShouldFail`
  - Kết quả ban đầu: `FAIL` (Đơn hàng vẫn thanh toán thành công dù coupon hết hạn).
- **Log trace lỗi (nếu có)**:
  - `NullReferenceException at PaymentService.cs: dòng 42`

---

## 3. Phân Tích Nguyên Nhân Gốc Rễ (Root Cause Analysis - RCA)

- **Nguyên nhân**:
  - Thiếu kiểm tra điều kiện hết hạn `coupon.ExpiredAt < DateTime.UtcNow` trước khi trừ tiền.
- **Dòng code gây lỗi**:
  - `src/Services/PaymentService.cs:42`

---

## 4. Giải Pháp Vá Phẫu Thuật (Surgical Patch)

- **Code thay đổi**:
  - Thêm điều kiện kiểm tra và ném ngoại lệ `CouponExpiredException`.
- **Phạm vi file sửa**:
  - Đúng 1 file: `src/Services/PaymentService.cs` (thêm 3 dòng).

---

## 5. Kết Quả Kiểm Chứng (Verification)

- [ ] Bài test tái hiện ban đầu đã chuyển từ **RED sang GREEN**.
- [ ] Chạy lại toàn bộ Unit Test của solution: **100% PASS** (Không lỗi hồi quy).

---

## Done when:
- Lỗi được tái hiện bằng test hoặc log, nguyên nhân gốc rễ được làm rõ, và bản vá tối thiểu được verify thành công.

## Next step:
- Bàn giao kết quả sửa lỗi cho người dùng hoặc merge bản vá.
