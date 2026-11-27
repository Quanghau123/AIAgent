# Rubric 5 Trục Thẩm Định Đặc Tả Liên Ngành (BA–Dev–QC)

Tài liệu tham chiếu chuyên sâu dùng kèm `SKILL.md`, tổng hợp tiêu chuẩn từ: **ISO/IEC/IEEE 29148**, **Three Amigos & Specification by Example** *(Gojko Adzic)*, **Back-of-the-Envelope Capacity Estimation** *(Jeff Dean Latency Numbers)*, **SEI ATAM**, **Software FMEA (SFMEA)** và **Engineering Design Doc / RFC Review**.

---

## Trục 1 — Làm Rõ Nghiệp Vụ & Bắt Mâu Thuẫn Công Thức *(ISO 29148 + Specification by Example)*

### 1.1. Bảng kiểm 5 thuộc tính chuẩn ISO/IEC/IEEE 29148

| Thuộc tính | Câu hỏi rà soát | Dấu hiệu lỗi thường gặp | Cách xử lý chuẩn |
| :--- | :--- | :--- | :--- |
| **Unambiguous** *(Đơn nghĩa)* | Hai người đọc khác nhau (BA và Dev) có thể hiểu theo 2 cách không? | Chữ cảm tính: *"hợp lệ", "phù hợp", "tối ưu", "nhanh", "gần nhất", "ưu tiên"* không kèm luật chọn hòa | Thay bằng công thức, thứ tự tie-breaker rõ ràng (ví dụ: `Priority DESC, CreatedAt ASC, Id ASC`) và ngưỡng số cụ thể |
| **Complete** *(Đầy đủ)* | Đã đủ input, output, biên, giá trị rỗng, trường hợp không đủ điều kiện chưa? | Chỉ tả Happy Path; quên `= 0`, `null`, hết hạn mức một phần, làm tròn dư/thiếu | Bắt buộc điền đủ **Decision Table** để phát hiện các ô tổ hợp bị bỏ trống |
| **Consistent** *(Nhất quán)* | Rule ở bước $k$ có đá với rule bước $k-1$ hoặc module khác không? | Tổng các phần chia theo tỷ lệ không bằng 100%; đổi trạng thái ở nơi A nhưng nơi B vẫn cho phép thao tác | Đối chiếu ma trận rule chéo & từ điển thuật ngữ thống nhất (không dùng 2 tên cho 1 khái niệm) |
| **Verifiable** *(Kiểm chứng được)* | QC có viết được test case xác định `Pass/Fail` khách quan không? | Kết quả phụ thuộc đánh giá chủ quan hoặc không có điều kiện đầu ra quan sát được | Định nghĩa bộ ví dụ **Given–When–Then** với dữ liệu số cụ thể trước khi chốt rule |
| **Feasible** *(Khả thi)* | Rule có thực thi được trong giới hạn dữ liệu, thời gian, đồng thời thực tế không? | Yêu cầu tính lại real-time `100%` dữ liệu lịch sử trong `200 ms` hoặc đồng bộ tức thì hệ thống offline | Phản biện sớm bằng Trục 2 & Trục 3 để thỏa thuận giới hạn hoặc đổi sang xử lý bất đồng bộ |

### 1.2. Kỹ thuật Decision Table & Example Mapping (Three Amigos)

Khi một bước có từ **2 điều kiện nghiệp vụ trở lên** hoặc có **công thức tính/làm tròn**:
1. Vẽ **Decision Table** (các điều kiện làm hàng, tổ hợp trường hợp làm cột, kết quả kỳ vọng ở hàng cuối). Mọi cột chưa có kết quả chính là **Red Card** phải đưa vào mục *"Vấn đề cần làm rõ và thảo luận"*.
2. Kiểm tra riêng bài toán **làm tròn & chia phần dư (Rounding & Remainder Allocation)**:
   - Tổng sau phân bổ có bắt buộc bằng tổng gốc không ($\sum phần = Tổng$)?
   - Nếu chia lẻ (ví dụ chia 10 đơn vị cho 3 nhóm), phần dư `+1` dồn vào nhóm đầu, nhóm cuối, hay nhóm có phần thập phân lớn nhất (Largest Remainder / Hamilton method)?

---

## Trục 2 — Đánh Giá Thuật Toán & Giải Thích Cho BA/QC *(Back-of-the-Envelope Estimation)*

### 2.1. Bảng hằng số chi phí chuẩn để quy đổi Big-O sang thời gian thực

Dev dùng bảng mốc gần đúng sau để tính nhẩm và giải thích bằng con số cho BA/QC:

| Thao tác | Độ trễ ước lượng | Ý nghĩa khi giải thích cho BA/QC |
| :--- | :--- | :--- |
| Duyệt tính toán trong RAM (`1` phần tử) | `~10–100 ns` | Vài trăm nghìn phép tính trong RAM gần như tức thời (`< 50 ms`), nhưng `100 triệu` phép tính bắt đầu mất vài giây |
| Đọc ngẫu nhiên 4KB từ SSD / DB Index lookup | `~150 µs` – `1 ms` | Lặp truy vấn DB bên trong vòng lặp (`N+1`): `1,000` lần gọi × `1 ms` = **`1 giây` chỉ cho tiền chờ ổ đĩa/DB** |
| Đọc tuần tự 1MB từ SSD | `~1 ms` | Kéo một lượt `1 batch` dữ liệu về RAM xử lý nhanh hơn nhiều so với hỏi DB từng dòng trong vòng lặp |
| 1 Round-trip mạng nội bộ (API $\leftrightarrow$ DB/Redis) | `~0.5–1 ms` | Gọi chéo 1,000 lần tuần tự trong 1 vòng lặp = tốn tối thiểu `0.5–1 giây` chỉ riêng chi phí mạng |
| Ngưỡng SLA thao tác CRUD tương tác UI | **`<= 200–500 ms`** | Vượt `2–3 giây` người dùng tưởng lag và bấm lưu lần 2 (gây double-submit); vượt `30 giây` timeout HTTP |

### 2.2. Mẫu bảng quy đổi bắt buộc cho bước có thuật toán/vòng lặp

Thay vì viết `O(N × D × S²)`, trình bày bảng sau để BA và QC cùng đánh giá:

| Kịch bản tải | Kích thước ví dụ (`N` tài nguyên × `D` ngày × `S` đơn vị) | Số lượt xử lý ước tính | Thời gian dự kiến & Rủi ro |
| :--- | :--- | :--- | :--- |
| Hiện tại (`×1`) | Ví dụ: `50 × 30 × 20` | `~600 nghìn` phép so sánh | `~300 ms` (cả DB) — tạm chấp nhận |
| Tăng trưởng (`×5`) | `250 × 60 × 30` | `~13.5 triệu` phép so sánh | `~4–8 giây` — vượt SLA CRUD, giữ lock lâu |
| Bùng nổ (`×10`) | `500 × 90 × 40` | `~72 triệu` phép so sánh | `> 20 giây` — timeout API, khóa chéo giao dịch khác |

### 2.3. 5 dấu hiệu thuật toán phải phản biện lại

1. **Vòng lặp lồng $\ge 3$ tầng** hoặc **`O(n²)` trên chiều mở rộng**: tìm cách dùng `HashMap / Dictionary`, `Prefix Sum / Difference Array`, `Interval Tree` hoặc `Sweep-Line` để đưa về `O(n log n)` hoặc `O(n)`.
2. **Truy vấn DB / gọi API bên trong vòng lặp (`N+1`)**: bắt buộc gom đọc 1 lần (`Bulk Preload`) trước vòng lặp xử lý trong RAM.
3. **Tính lặp lại kết quả trung gian giống hệt nhau**: tách hàm thuần và cache theo khóa `(InputHash)` trong phạm vi xử lý.
4. **Sắp xếp lại toàn bộ tập dữ liệu sau mỗi lần thêm 1 phần tử**: cân nhắc `Priority Queue (Heap)` hoặc chỉ sắp lại đúng phân vùng thay đổi.
5. **Trộn lẫn bước đọc/tính nặng với luồng đồng bộ người dùng đang chờ**: đề xuất tính bất đồng bộ (Background Worker / Outbox) nếu nghiệp vụ cho phép trễ vài giây.

---

## Trục 3 — Hiệu Năng, Khả Năng Mở Rộng & Trade-Off *(Incremental vs Full + SEI ATAM)*

### 3.1. Ma trận chọn chiến lược tính toán lại khi CRUD

| Tiêu chí | Full Recomputation (Xóa hết tính lại) | Incremental / Delta Update (`Dirty-Range`) | Pre-aggregated / Eventual Projection |
| :--- | :--- | :--- | :--- |
| **Khi nào dùng** | Tập dữ liệu nhỏ cố định (`< vài trăm` phần tử), không chia sẻ tài nguyên với luồng khác | Chỉ một lát cắt (`ngày`, `tài nguyên`, `nhánh`) thay đổi; cần phản hồi CRUD tính bằng `ms` | Bảng tổng hợp/thống kê chỉ phục vụ đọc nhiều, chấp nhận độ trễ nhất quán vài giây |
| **Chi phí ghi (Write Amplification)** | Tăng tuyến tính hoặc bậc hai theo toàn bộ lịch sử | Chỉ tỷ lệ với phần `Delta` bị sửa | Phân tán ghi sang worker nền, API chính rất nhẹ |
| **Độ phức tạp & Rủi ro** | Code đơn giản nhất nhưng dễ sập hiệu năng + khóa chéo khi mở rộng | Cần xác định chính xác tập ảnh hưởng (`Impact Scope`); tránh sai lệch tích lũy theo thời gian | Cần Outbox / Idempotency và chiến lược đọc khi dữ liệu chưa kịp đồng bộ |

### 3.2. Nhận diện Sensitivity Points & Tradeoff Points *(SEI ATAM)*

Mỗi đề xuất kiến trúc/nghiệp vụ ở bước phức tạp phải chỉ rõ 2 điểm sau:
- **Sensitivity Point (Điểm nhạy)**: Tham số hoặc thiết kế nào chỉ cần đổi nhỏ là làm gãy một thuộc tính hệ thống (ví dụ: *số lượng khung giờ chia nhỏ từ `1 giờ` xuống `1 phút` làm số bản ghi bùng nổ **×60**, tràn RAM và vỡ index*).
- **Tradeoff Point (Điểm đánh đổi)**: Quyết định nào làm tăng thuộc tính A nhưng kéo tụt thuộc tính B (ví dụ: *khóa bi quan toàn tài nguyên bảo đảm 100% không dư/thiếu tại cùng 1 ms, nhưng làm giảm **throughput CRUD đồng thời** xuống còn 1 giao dịch tuần tự*).

---

## Trục 4 — Tính Nhất Quán, Ảnh Hưởng Dây Chuyền & Đồng Thời *(Software FMEA + Contention Control)*

### 4.1. Bảng Software FMEA & Đường Lan Truyền Lỗi (Ripple Effect)

Với mỗi thao tác tính toán hoặc chuyển trạng thái quan trọng, truy vết ít nhất 3 câu hỏi:
1. **Failure Mode**: Bước này sai kiểu gì? *(Lệch `+1/-1` đơn vị, tính thiếu ngày cuối, ghi một nửa rồi timeout, đè cập nhật đồng thời)*.
2. **Ripple Effect (Ảnh hưởng dây chuyền)**: Sai lệch ở bước này làm CRUD của **thực thể khác / chu kỳ khác** cùng chia sẻ tài nguyên bị lỗi gì? *(Ví dụ: một bản ghi bị giữ chỗ ma làm toàn bộ thực thể khác báo hết chỗ hoặc khóa ghi dây chuyền)*.
3. **Recovery & Detection (Phát hiện & Tự chữa)**: Làm sao biết đã sai và khôi phục không cần sửa tay DB?
   - **Invariant Check tại điểm chốt (Write Boundary)**: Trước khi `Commit`, kiểm tra tổng đã phân bổ $\le$ tổng khả dụng và mọi bất biến $\ge 0$.
   - **Reconciliation Batch Job**: Tác vụ đối soát định kỳ (chạy off-peak, chia chunk nhỏ dùng OCC) tự phát hiện lệch giữa `Master Aggregate` và `Detail Slots` để cảnh báo hoặc bù trừ có kiểm soát.

### 4.2. Kiểm soát tranh chấp tài nguyên dùng chung (Shared-Resource Contention)

1. **Lock Granularity (Độ mịn của khóa)**: Khóa ở hạt nhỏ nhất đại diện cho tài nguyên tranh chấp (ví dụ `(ResourceId, Date)`), **tuyệt đối tránh khóa ở bảng cha hoặc chiến dịch tổng** nếu không cần thiết.
2. **Global Lock Ordering (Thứ tự khóa toàn cục)**: Khi 1 giao dịch cần khóa nhiều tài nguyên `[(R3, D2), (R1, D5)]`, **bắt buộc sort danh sách khóa theo thứ tự xác định trước (`ResourceId ASC, Date ASC`)** để triệt tiêu deadlock vòng tròn giữa 2 request chạy song song.
3. **Optimistic Concurrency Control (`RowVersion`) & Atomic CAS**: Với xung đột ít-trung bình, ưu tiên `UPDATE ... WHERE Reserved + @qty <= Capacity` hoặc `RowVersion` + retry ngắn thay vì giữ transaction lock qua nhiều bước tính toán nặng.
4. **Idempotency & Double-Submit Guard**: Mọi bước ghi/tạo quan trọng phải an toàn khi client bấm lưu 2 lần hoặc retry mạng.

---

## Trục 5 — Khả Năng Triển Khai, Kiểm Thử Độc Lập & Bảo Trì *(RFC / Design Doc Review)*

1. **Alternatives Considered (Các phương án đã cân nhắc)**: Với bước có quyết định kiến trúc/thuật toán lớn, nêu ngắn gọn tối thiểu **2 hướng tiếp cận** (kèm hướng tối giản nếu giữ spec cũ) và lý do chọn/loại.
2. **Pure Calculation Kernel (Tách nhân tính toán thuần)**: Tách riêng công thức tính/phân bổ khỏi tầng DB/EF Core/HTTP để chạy được **hàng trăm unit test thuần bộ nhớ trong < 100 ms** và thay đổi 1 quy tắc mà không phải sửa hạ tầng lưu trữ.
3. **Rule Isolation & Coupling Audit**: Thay đổi 1 biến số nghiệp vụ có làm vỡ dây chuyền sang bao nhiêu service/bảng?
4. **Safe Rollout & Migration (*Expand & Contract*)**: Khi đổi quy tắc nghiệp vụ trên hệ thống đang có dữ liệu cũ (như Phase 1 $\rightarrow$ Phase 2), dữ liệu cũ chạy theo rule cũ hay phải migrate? Có cần **Feature Flag** bật từng nhóm để dễ rollback không?
