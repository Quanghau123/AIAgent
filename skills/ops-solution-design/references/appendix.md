# Phụ lục Ops Solution Design (Backend/Frontend boundary & mẫu Solution Design Summary)

> Phụ lục tách ra từ `skills/ops-solution-design/SKILL.md` để phần bắt buộc nằm gọn trong giới hạn 24.000 byte mà Antigravity nạp. Nội dung giữ nguyên, không rút gọn.

## 4. Ranh Giới Phân Định Trách Nhiệm Backend vs Frontend (Anti-Backend Overreach)

Khi trợ lý AI tham gia thiết kế và lập trình Backend, một hiện tượng rất phổ biến là **AI quá ham công việc (Overreach)**, tự ý ôm đồm các xử lý vốn thuộc về Frontend. Hậu quả là làm suy giảm nghiêm trọng hiệu năng hệ thống và phá vỡ kiến trúc.

### 4.1. 4 Hậu Quả Chí Mạng Khi Backend Làm Thay Frontend

1. **Gây Nghẽn CPU & Bộ Nhớ Server**:
   - Backend tốn tài nguyên CPU xử lý chuỗi (String formatting, Regex, ghép chuỗi văn bản, tính màu sắc, dịch đa ngôn ngữ).
   - Tăng áp lực dọn rác (Garbage Collection allocations) trên mỗi request API.
2. **Kéo Theo Bão JOIN Cơ Sở Dữ Liệu (JOIN Hell)**:
   - Vì cố tính sẵn các cờ giao diện (`CanEdit`, `IsApprovable`, `BadgeColor`), Backend buộc phải JOIN thêm 2-3 bảng phụ chỉ để lấy metadata hiển thị.
3. **Phình To Payload Mạng (Network Latency)**:
   - Trả về các chuỗi định dạng dài dòng khiến kích thước JSON tăng gấp 3–5 lần, làm chậm tốc độ tải trang trên mạng di động.
4. **Trói Chặt API Vào Giao Diện Cụ Thể (UI-Coupled API)**:
   - API mất tính tái sử dụng. Khi ứng dụng Mobile hay Web cần giao diện khác nhau, Backend lại phải viết thêm endpoint riêng biệt.

### 4.2. Ma Trận Ranh Giới Trách Nhiệm (Responsibility Matrix)

| Trách Nhiệm | Backend (Source of Truth) | Frontend (Presentation Layer) |
|---|---|---|
| **Dữ liệu thời gian** | Trả về ISO-8601 UTC string (`2026-11-10T14:30:00Z`) hoặc Unix Epoch. | Định dạng theo múi giờ client và ngôn ngữ người dùng (`14:30 10/11/2026`). |
| **Tiền tệ & Số học** | Trả về số nguyên hoặc decimal thô (`1500000`, `12.5`). | Thêm ký hiệu tiền tệ, dấu phân cách hàng nghìn (`1.500.000 ₫`, `$1,500.00`). |
| **Trạng thái hiển thị** | Trả về Enum hoặc mã trạng thái số (`Status = 1` hoặc `"PENDING"`). | Tự quyết định mã màu CSS, nhãn text, icon (`#FFA500`, badge "Chờ duyệt"). |
| **Quyền hạn & Nút bấm** | Bảo vệ ở tầng API (`Authorize`, `Forbidden 403`). Trả về quyền/role thô. | Tự tính toán ẩn/hiện hoặc disable nút bấm dựa trên quyền và trạng thái màn hình. |
| **Đa ngôn ngữ (i18n)** | Trả về `ErrorCode` chuẩn (`"VOUCHER_EXPIRED"`) kèm params cần thiết. | Tra cứu từ điển i18n client (`vi.json`, `en.json`) để render thông báo thân thiện. |
| **Dữ liệu danh mục nhỏ** | Trả về danh sách đầy đủ một lần duy nhất nếu `< 100` phần tử tĩnh. | Tự lưu cache trên client, lọc (filter), tìm kiếm và sắp xếp trong bộ nhớ RAM. |
| **Biểu mẫu & Validation** | Xác thực bất biến nghiệp vụ, kiểm tra toàn vẹn DB trước khi ghi. | Kiểm tra định dạng Regex, độ dài ký tự ngay tức thì trên UI (Client-side fast feedback). |
| **Sắp xếp & Lọc phụ** | Phân trang tập dữ liệu lớn (`Offset`/`Cursor`), sắp xếp trường chính. | Sắp xếp lại danh sách hiển thị trên trang hiện tại theo tương tác người dùng. |

### 4.3. 6 Điều Cấm Kỵ Backend Không Được Làm Thay Frontend

1. **Cấm tính cờ giao diện (View-State Flags)**: Không tạo các trường `IsDisabled`, `CanClick` trên DTO nếu client có thể tự suy ra từ `Status`.
2. **Cấm trả chuỗi định dạng (Formatted Strings)**: Không trả về trường ngày giờ hay tiền tệ đã format text dạng hiển thị.
3. **Cấm sinh mã màu hoặc kiểu dáng giao diện**: Không trả về hex color (`#FF0000`), class CSS hoặc icon name từ business API.
4. **Cấm hard-code thông báo dịch đa ngôn ngữ**: Luôn dùng mã lỗi định danh (`ErrorCode`) thay vì chuỗi văn bản cứng làm mất tính linh hoạt.
5. **Cấm phân trang vi mô (Micro-Paging)**: Với các danh mục nhỏ (< 100 items), cấm thiết kế endpoint phân trang phức tạp gây bão gọi API.
6. **Cấm ghép chuỗi hiển thị tổng hợp (String Concatenation Hell)**: Không ghép chuỗi dạng `"Đã giao hàng vào 10/11 lúc 14:00 bởi tài xế Hậu"`; hãy trả cấu trúc dữ liệu nguyên thủy để Frontend tự ghép theo component UI.

### 4.4. Quy Tắc Quyết Định Phân Chia (Decision Framework: Backend vs Frontend)

Khi phân vân một tác vụ nên do Backend hay Frontend xử lý, áp dụng 3 câu hỏi quyết định:
1. **Câu hỏi Bảo mật & Bất biến (Security & Invariant)**: "Nếu Client sửa đổi dữ liệu này thì tiền bạc, tồn kho hay quyền hạn có bị gian lận không?" $\rightarrow$ NẾU CÓ, BẮT BUỘC BACKEND PHẢI GIỮ VÀ VALIDATE.
2. **Câu hỏi Thiết bị & Ngữ cảnh (Context & Localization)**: "Dữ liệu này hiển thị phụ thuộc vào kích thước màn hình, múi giờ hay ngôn ngữ thiết bị?" $\rightarrow$ NẾU CÓ, BẮT BUỘC FRONTEND PHẢI TÍNH TOÁN.
3. **Câu hỏi Chi phí Tải (Compute & Payload Cost)**: "Thực hiện phép tính này trên 1 triệu client phân tán tốt hơn hay dồn hết về 1 cụm server backend?" $\rightarrow$ DỒN CHO CLIENT (Frontend) ĐỂ GIẢM TẢI SERVER.

---

## 10. Mẫu Tài Liệu Thiết Kế (Solution Design Summary)

```text
======================= SOLUTION DESIGN SUMMARY =======================
1. Bài Toán Nghiệp Vụ:
   - Xử lý hoàn tiền cho đơn hàng hủy với bảo đảm không hoàn 2 lần.

2. Database Baseline Design:
   - Bảng mới/sửa: Orders, OrderRefunds (Id, OrderId, Amount, Status, Reason, CreatedAt).
   - Quan hệ: Orders (1) <---> (N) OrderRefunds (Restrict delete).
   - Index: IX_OrderRefunds_OrderId_Status (tìm kiếm và chống trùng).
   - Derived Data: RefundableAmount tính Realtime = TotalAmount - Sum(ApprovedRefunds).

3. Pattern Được Lựa Chọn:
   - Idempotency Key qua Redis (TTL 24h) + Transactional Outbox gửi Event sang ví tiền.

4. Lý Do Lựa Chọn & Trade-Off:
   - Chấp nhận tăng độ trễ 1-2 giây để đổi lấy bảo đảm 100% không hoàn tiền trùng lặp.
   - Chi phí hạ tầng tối thiểu vì tận dụng Redis và Postgres có sẵn của repo.

5. Kế Hoạch Triển Khai (Phases):
   - Phase 1: Thiết kế bảng OrderRefunds, Entity và cấu hình EF Core.
   - Phase 2: Viết RefundOrderService bảo vệ bất biến đơn hàng.
   - Phase 3: Viết 3 Unit Test (Invariant, Inversion, Idempotency).
   - Phase 4: Thêm Endpoint POST /api/orders/{id}/refund.
======================================================================
```

---
