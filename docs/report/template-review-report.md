# Template: Báo Cáo Code Review Đa Chiều (Review Report)

Template này dùng cho **Nhánh 5: Review Code & Audit Chất Lượng**. Mục tiêu: **Soi chiếu diff dưới 5 góc nhìn chuyên sâu và cung cấp code sửa mẫu trực quan.**

---

## 1. Thông Tin Đợt Review

- **Phạm vi review**: Branch, Commit range hoặc PR URL
- **Module / Hệ thống**: `<Tên module>`
- **Ngày review**: `YYYY-MM-DD`
- **Kết luận chung (Verdict)**: 🟢 Pass | 🟡 Pass with notes | 🔴 Needs changes

---

## 2. Bảng Xếp Hạng Các Vấn Đề Phát Hiện (Findings)

| Mức độ | Vị trí file & dòng | Trục đánh giá | Tóm tắt vấn đề |
|---|---|---|---|
| 🔴 **Critical** | `src/.../PaymentService.cs:45` | Concurrency | Dùng `.Result` gây Sync-Over-Async |
| 🟠 **High** | `src/.../OrderRepository.cs:88` | Database | Lỗi N+1 query bên trong vòng lặp foreach |
| 🟡 **Medium** | `src/.../OrdersController.cs:30` | Performance | Thiếu giới hạn phân trang trần (`MaxPageSize`) |
| 🟢 **Low / Nit** | `src/.../CreateOrderRequest.cs:12` | Clean Code | Tên biến viết hoa chưa đúng convention C# |

---

## 3. Chi Tiết Lỗi & Đề Xuất Sửa Đổi (Before vs After)

### Phát hiện 1: [🔴 Critical] Sync-Over-Async tại `PaymentService.cs:45`
- **Rủi ro**: Gây khóa cứng luồng của ThreadPool dưới tải cao, dẫn tới sập server.
- **Code hiện tại (Before)**:
```csharp
var result = _gateway.ProcessAsync(request).Result;
```
- **Code đề xuất sửa (After)**:
```csharp
var result = await _gateway.ProcessAsync(request, cancellationToken);
```

---

## 4. Đánh Giá Tổng Thể Theo 5 Trục

1. **Tính đúng đắn (Correctness)**: Logic tính toán chính xác, các bất biến nghiệp vụ được bảo vệ.
2. **Hiệu năng & Database**: Không có rò rỉ kết nối hay query lặp vô ích.
3. **Bất đồng bộ & Tài nguyên**: CancellationToken được truyền thông suốt.
4. **Bảo mật & Dữ liệu**: Không lộ secret, password hoặc thông tin thẻ trong log.
5. **Kiến trúc & Ranh giới**: Tuân thủ The Dependency Rule, không có module rác.

---

## Done when:
- Toàn bộ các phát hiện được phân loại mức độ rõ ràng kèm code sửa trước-sau, và đưa ra kết luận phán quyết.

## Next step:
- Chờ người dùng duyệt các đề xuất sửa đổi trước khi tiến hành chỉnh sửa mã nguồn.
