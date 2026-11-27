# Khuôn Mẫu Đầu Ra Theo Từng Bước (`flow-spec-review`)

Áp dụng khuôn mẫu này cho **mỗi bước** trong tài liệu phân tích/đặc tả nghiệp vụ. Giữ nguyên nội dung gốc của bước (nếu đang rà soát tài liệu có sẵn), bổ sung phần phân tích liên ngành phù hợp theo **Adaptive Scope**, và **bắt buộc kết thúc bước bằng mục `### Vấn đề cần làm rõ và thảo luận`**.

---

## Khuôn mẫu cho 1 bước

```markdown
## Bước [N]: [Tên bước]

[Giữ nguyên hoặc trình bày nội dung mô tả nghiệp vụ của bước N]

### Kiểm chứng & Đánh giá kỹ thuật (BA–Dev–QC)

> *(Chỉ đưa các phần phù hợp theo Adaptive Scope của bước; phần không chạm ghi ngắn 1 dòng `N/A — <lý do>` hoặc lược bỏ phần thừa cho bước CRUD đơn giản.)*

- **Decision Table / Ví dụ dữ liệu (nếu có công thức hoặc nhiều nhánh điều kiện):**

| Trường hợp | Điều kiện 1 | Điều kiện 2 | Kết quả kỳ vọng | Trạng thái rõ ràng |
|---|---|---|---|---|
| Case 1 (Happy path) | ... | ... | ... | Đã rõ |
| Case 2 (Biên / Lẻ) | ... | ... | `[Cần xác nhận]` | Mở — xem Mục [N.1] |

- **Ước lượng thuật toán & Quy mô cho BA/QC (nếu có vòng lặp, phân bổ hoặc CRUD tính lại):**
  - *Cách xử lý dự kiến:* `[Diễn giải bằng lời dễ hiểu — độ phức tạp kỹ thuật O(...)]`
  - *Tác động theo quy mô:* Hiện tại (`×1`: ... phép tính, ~`... ms`) $\rightarrow$ Tăng `×5` (~`...`) $\rightarrow$ Tăng `×10` (~`...`).
  - *Chiến lược cập nhật & Khóa đồng thời:* `[Full vs Incremental Dirty-Range · Lock Granularity & Lock Ordering · Rollback/Reconciliation nếu có]`.

- **Ảnh hưởng dây chuyền / Rủi ro FMEA (nếu sai lệch làm hỏng dữ liệu khác):**
  - `[Nếu bước này lệch ±1 đơn vị / timeout giữa chừng → lan sang thành phần X → cách phát hiện & khôi phục Y]`

### Vấn đề cần làm rõ và thảo luận

> *(Đặt ngay cuối Bước [N]. Liệt kê đầy đủ mọi vấn đề nghiệp vụ, thuật toán, hiệu năng, đồng thời hoặc khả năng bảo trì phát hiện tại bước này.)*

#### Vấn đề [N.1]: [Tên ngắn gọn của vấn đề]
1. **Vấn đề:** [Mô tả rõ điểm chưa thống nhất, mâu thuẫn rule, nút cổ chai `O(...)`, rủi ro mất nhất quán hoặc khó mở rộng/bảo trì tại bước này.]
2. **Câu hỏi cần thảo luận:**
   - `[BA]` [Câu hỏi chốt mục tiêu/quy tắc/ngoại lệ nghiệp vụ]
   - `[QC]` [Câu hỏi chốt điều kiện biên, tiêu chí kiểm chứng Pass/Fail]
   - `[Dev]` [Câu hỏi chốt giới hạn kỹ thuật, tính lại cục bộ, độ mịn lock hoặc phương án lưu trữ]
3. **Đề xuất giải pháp:** [Phương án xử lý cụ thể + so sánh ngắn với phương án thay thế & trade-off để BA/Dev/QC phản biện và chốt.]
4. **Trạng thái:** `OPEN (BLOCKING)` | `OPEN (NON-BLOCKING)` | `RESOLVED — <tóm tắt quyết định đã chốt>`
```

---

## Bảng Tổng Hợp Gate Ở Cuối Tài Liệu (Chỉ dùng làm mục lục điều hướng)

> **Lưu ý:** Bảng dưới **KHÔNG thay thế** mục `Vấn đề cần làm rõ và thảo luận` ở cuối từng bước; chỉ đóng vai trò danh mục theo dõi trạng thái mở/đóng trước khi chuyển sang bước `plan-agent`.

| Mã vấn đề | Thuộc bước | Mức chặn | Đối tượng cần chốt | Trạng thái |
|---|---|---|---|---|
| `[N.1]` | Bước `[N]` | `BLOCKING` | `[BA]`, `[Dev]` | `OPEN` |
| `[N.2]` | Bước `[N]` | `NON-BLOCKING` | `[QC]` | `RESOLVED` |
