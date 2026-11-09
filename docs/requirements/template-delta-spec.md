# Template: Delta Spec (Đặc Tả Thay Đổi Nhỏ / Mở Rộng)

Template này dùng cho **Nhánh 2: Mở rộng / Thêm tính năng nhỏ**. Mục tiêu: **Chỉ tập trung vào phần thay đổi, không viết lại toàn bộ tài liệu từ đầu.**

---

## 1. Thông Tin Chung

- **Tên tính năng / Mở rộng**: <Tên thay đổi>
- **Module liên quan**: <Tên module hiện tại>
- **Artifact Group Slug**: `<artifact-group-slug>`
- **Ngày tạo**: `YYYY-MM-DD`
- **Trạng thái**: Draft | Approved

---

## 2. Phân Tích Vùng Chạm (Blast Radius)

- **Các file và class bị ảnh hưởng trực tiếp**:
  - `src/...`: <Mô tả điểm chạm>
- **Các thành phần đang gọi tới module này (Callers)**:
  - `<Caller 1>`: <Có bị ảnh hưởng không?>

---

## 3. Bảng Đối Chiếu Thay Đổi (Delta Comparison)

| Yếu tố | Hành vi / Trạng thái CŨ | Hành vi / Trạng thái MỚI |
|---|---|---|
| **API Contract / DTO** | Không có trường `DiscountPercent` | Bổ sung trường `DiscountPercent` (tùy chọn) |
| **Logic nghiệp vụ** | Tính giá theo đơn giá gốc | Nếu có `DiscountPercent`, giảm trừ tiền trước thuế |
| **Database Schema** | Bảng không có cột mới | Thêm cột `discount_percent numeric(5,2)` |
| **Validation Rule** | Không có | `DiscountPercent` phải nằm trong khoảng từ 0 đến 100 |

---

## 4. Bất Biến Nghiệp Vụ Cần Bảo Vệ (Invariants to Preserve)

- [ ] Các đơn hàng cũ không có `DiscountPercent` vẫn phải tính toán chính xác như trước.
- [ ] Tổng tiền thanh toán cuối cùng không bao giờ được âm.

---

## 5. Kế Hoạch Thực Thi Nhanh (Mini Plan)

1. Bước 1: Cập nhật Request DTO và bổ sung FluentValidation rule.
2. Bước 2: Cập nhật Service tính toán và thêm 1 Unit Test cho trường hợp có discount.
3. Bước 3: Chạy lại toàn bộ Unit Test cũ của module để bảo đảm không có lỗi hồi quy.

---

## Done when:
- Bản đặc tả Delta Spec nêu rõ vùng chạm, bảng đối chiếu cũ-mới và kế hoạch thực thi 1-2 bước.

## Next step:
- Bắt tay vào sửa đổi mã nguồn và bổ sung unit test tương ứng.
