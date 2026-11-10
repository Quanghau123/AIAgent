---
name: ops-solution-design
description: >
  Cẩm nang thiết kế giải pháp và kiến trúc kỹ thuật: lựa chọn pattern (Outbox, Idempotency, Concurrency, Cache), ma trận đánh giá trade-off và chia nhỏ phase thực thi an toàn.
---
# Architecture & Solution Design Framework

Skill này cung cấp quy trình và các mẫu thiết kế giải pháp kỹ thuật chuẩn mực cho bài toán phân tán.
Nó tập trung vào tính toàn vẹn dữ liệu, hiệu năng cao và phân rã task an toàn trước khi lập trình.

---

## 1. Nguyên Tắc Thiết Kế Cốt Lõi

1. **Tuân thủ quy ước có sẵn**: Nếu dự án đã có convention ổn định (ví dụ đã dùng MediatR + EF Core), ưu tiên mở rộng theo convention đó. Không tự ý đẻ thêm công nghệ/thư viện mới nếu không có lý do kiến trúc bắt buộc.
2. **Không làm kiến trúc trên giấy**: Mọi quyết định thiết kế phải giải quyết được một rủi ro thực tế (Data inconsistency, Race condition, Network timeout, High latency).
3. **Database-First Design Baseline (Nền Tảng CSDL Chuẩn Hóa)**:
   - Khi phát triển tính năng mới, bắt buộc phải thiết kế mô hình dữ liệu (Database Schema, Tables, Entities, Relationships, Indexes, Nullability và Constraints) chuẩn mực ngay từ đầu.
   - Cơ sở dữ liệu là chân đế vững chắc; một thiết kế CSDL chuẩn xác giúp luồng logic, code nghiệp vụ và toàn bộ hệ thống phía sau chạy trơn tru, mạch lạc và ít rủi ro refactor.
4. **Phân rã thành các phase nhỏ có thể kiểm chứng độc lập**: Không dồn toàn bộ thay đổi lớn vào một lần sửa duy nhất.

---

## 2. Quy Chuẩn Thiết Kế Cơ Sở Dữ Liệu Ban Đầu (Database Design Baseline)

Trước khi viết bất kỳ dòng mã logic dịch vụ nào, Solution Design bắt buộc phải chốt sơ đồ và chuẩn hóa CSDL:

### 2.1. Các Thành Phần Cần Xác Định Rõ Ràng

1. **Danh Sách Bảng & Thực Thể (Entities & Tables)**:
   - Tên bảng theo chuẩn số nhiều hoặc quy ước dự án (`Orders`, `Invoices`, `CartItems`).
   - Khóa chính (Primary Key): UUIDv7 hoặc BigInt Identity tuần tự theo thời gian. Tránh UUIDv4 ngẫu nhiên gây phân mảnh B-Tree.
2. **Quan Hệ Giữa Các Bảng (Relationships & Cardinality)**:
   - Xác định rõ quan hệ 1-1, 1-N, N-N (kèm bảng liên kết trung gian).
   - Ràng buộc khóa ngoại (Foreign Keys) và chiến lược Cascade (Restrict / Cascade / SetNull).
3. **Chiến Lược Đánh Chỉ Mục (Indexing Strategy)**:
   - Đánh chỉ mục đơn/kết hợp (Composite Index) cho các cột thường xuyên nằm trong mệnh đề `WHERE`, `ORDER BY` hoặc điều kiện phân trang.
   - Chỉ mục duy nhất (Unique Index) cho các trường mã định danh (`Code`, `Slug`, `ReferenceNo`) để chặn race condition ở mức DB.
4. **Xử Lý Dữ Liệu Tính Toán (Derived Data Matrix)**:
   - Áp dụng nguyên tắc: Realtime Projection tại `Select` DTO (với dữ liệu thời gian/UI) vs Persisted Column / Stored Computed Column (khi cần Filter/Sort hoặc lưu Audit Snapshot tài chính).
5. **Nullability & Giá Trị Mặc Định (Constraints)**:
   - Rõ ràng trường nào được phép `NULL`, trường nào `NOT NULL`, giá trị `DEFAULT` và kiểu dữ liệu chính xác (ví dụ: `decimal(18,2)` cho tiền tệ).

---

## 3. Chỉ Dẫn Thiết Kế CSDL Thực Dụng Theo Quy Mô (Scale-Aware Database Design & Anti-JOIN-Hell)

Học từ các bài học thực chiến (như bài toán ứng dụng đổi quà / loyalty bị nghẽn do JOIN 7-8 bảng):

### 3.1. Triệt Tiêu "Bệnh Cuồng Chuẩn Hóa" & JOIN Hell
- **Quy Tắc Tối Đa 2–3 JOIN (Rule of Max 2-3 Joins)**: Một query màn hình người dùng hoặc một transaction ghi không được phép JOIN quá 3 bảng.
- **Phi Chuẩn Hóa Có Kiểm Soát (Controlled Denormalization)**:
  - Khi dữ liệu ít biến động nhưng tần suất đọc cực cao (ví dụ: `RewardTitle`, `PartnerName`, `ThumbnailUrl`), sao chép trực tiếp vào bảng giao dịch.
  - Không bắt buộc phải JOIN ngược lại 4 tầng bảng cha chỉ để lấy 1 cái tên hiển thị trên app di động.
- **Bảo Toàn Audit Snapshot Bất Biến**:
  - Giao dịch đổi quà hoặc đơn hàng phải lưu cứng giá trị tại thời điểm chốt (`PointsCostSnapshot`, `PriceSnapshot`, `VoucherCode`).
  - Nếu Catalog sau này đổi giá hoặc xóa sản phẩm, lịch sử giao dịch cũ không bị biến dạng.

### 3.2. 7 Anti-Patterns Trong Thiết Kế Cơ Sở Dữ Liệu

| Anti-Pattern | Hậu Quả Tai Hại | Cách Khắc Phục Chuẩn Mực |
|---|---|---|
| **Over-Normalization** | JOIN 6-9 bảng cho một màn hình đơn giản | Phi chuẩn hóa có kiểm soát: nhúng trường đọc phổ biến vào bảng chính. |
| **EAV (Entity-Attribute-Value)** | Bảng động `(EntityId, Key, Value)` | Dùng cột `JSONB` có chỉ mục GIN cho thuộc tính động; giữ trường cố định làm cột vật lý. |
| **Random UUID v4 làm Clustered PK** | B-Tree Page Splits, phình to đĩa và nghẽn ghi | Dùng `UUIDv7` (thời gian tuần tự) hoặc `BIGINT IDENTITY` để bảo vệ hiệu năng ghi. |
| **God Database (Dùng chung 1 schema)** | Query nặng của CMS/Report làm tê liệt luồng mua sắm | Tách Read Model: dùng Redis hoặc Read Replica/Elasticsearch cho tra cứu CMS. |
| **Thiếu Covering Index** | Database phải Bookmark Lookup / Table Scan | Tạo Composite Index bám sát câu lệnh `WHERE` và sắp xếp kèm `INCLUDE`. |
| **Bỏ Quên State Machine** | Dữ liệu kẹt ở trạng thái lửng lơ khi timeout | Thiết kế rõ enum vòng đời trạng thái (`Pending -> Processing -> Completed/Failed`). |
| **Tham Chiếu Động Vào Bảng Giá** | Sửa giá ở CMS làm nhảy sai lịch sử đơn hàng cũ | Bắt buộc lưu cứng Snapshot giá và điểm tại thời điểm giao dịch. |

### 3.3. Phân Tách Ranh Giới Đọc/Ghi (Read/Write Segregation)
- **Tầng Ghi (Transactional Write)**: Tinh gọn tối đa, bảo vệ toàn vẹn bằng ACID và `RowVersion` (Optimistic Concurrency).
- **Tầng Đọc (High-Throughput Read)**: Dùng Projection `Select` DTO phẳng hoặc Cache-Aside qua Redis.

---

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

## 5. Catalog 4 Mẫu Kiến Trúc Thực Chiến Cho .NET

### 5.1. Transactional Outbox Pattern (Giải Quyết Vấn Đề Dual-Write)

- **Bài toán**: Khi một thao tác vừa phải lưu dữ liệu vào Database, vừa phải gửi thông điệp ra Message Broker (RabbitMQ / Kafka / Redis Stream). Nếu DB lưu thành công nhưng gửi message thất bại, dữ liệu giữa 2 hệ thống bị lệch nhau.
- **Giải pháp Outbox**:
  1. Trong cùng một Local Database Transaction: Lưu Entity chính và chèn một bản ghi sự kiện vào bảng `OutboxMessages`.
  2. Một Background Worker riêng đọc các bản ghi từ bảng `OutboxMessages`, bắn vào Message Broker và đánh dấu `ProcessedAt = UtcNow`.
- **Mã nguồn thiết kế mẫu**:

```csharp
// Trong Transaction Scope
await using var tx = await _context.Database.BeginTransactionAsync(ct);

// 1. Lưu thay đổi nghiệp vụ
_context.Orders.Add(order);

// 2. Lưu sự kiện vào Outbox Table
_context.OutboxMessages.Add(new OutboxMessage
{
    Id = Guid.NewGuid(),
    Type = nameof(OrderCreatedEvent),
    Payload = JsonSerializer.Serialize(new OrderCreatedEvent(order.Id)),
    CreatedAt = DateTime.UtcNow
});

await _context.SaveChangesAsync(ct);
await tx.CommitAsync(ct);
```

---

### 5.2. Kiểm Soát Tranh Chấp: Optimistic Concurrency vs Distributed Lock

- **Khi nào chọn Optimistic Concurrency (Khóa Lạc Quan)**:
  - Khi tần suất tranh chấp thấp (người dùng thỉnh thoảng mới sửa cùng lúc).
  - Sử dụng cột `RowVersion` / `xmin` trong Postgres hoặc `[Timestamp]` trong SQL Server.
  - EF Core sẽ tự động ném `DbUpdateConcurrencyException` nếu dữ liệu đã bị sửa bởi request khác $\rightarrow$ Trả về mã HTTP `409 Conflict`.
- **Khi nào chọn Distributed Lock (Khóa Phân Tán qua Redis)**:
  - Khi tần suất tranh chấp cực cao (Flash sale, tranh vé xem phim, ví điện tử).
  - Phải có cơ chế Release lock trong khối `finally` và có TTL (Time-To-Live) chống deadlock khi node bị crash.

```csharp
// Mẫu sử dụng RedLock / Distributed Lock
var lockKey = $"lock:wallet:{userId}";
if (await _distributedLock.AcquireAsync(lockKey, expiry: TimeSpan.FromSeconds(5)))
{
    try {
        await DeductBalanceAsync(userId, amount, ct);
    } finally {
        await _distributedLock.ReleaseAsync(lockKey);
    }
}
```

---

### 5.3. Idempotency Key Pattern (Chống Trừ Tiền & Thao Tác Trùng Lặp)

- **Bài toán**: Client bấm nút thanh toán 2 lần do mạng lag, hoặc Payment Gateway tự động retry webhook $\rightarrow$ Người dùng bị trừ tiền 2 lần.
- **Giải pháp**:
  1. Yêu cầu Client gửi kèm header `X-Idempotency-Key` (hoặc lấy hash của OrderId + Action).
  2. Middleware hoặc Service kiểm tra:
     - Nếu Key chưa tồn tại: Lưu Key vào Redis/DB với trạng thái `Processing`.
     - Nếu Key đang `Processing`: Trả về `409 Conflict` (yêu cầu chờ).
     - Nếu Key đã `Completed`: Trả lại đúng Response đã lưu trước đó mà không thực thi lại logic trừ tiền.

---

### 5.4. Chiến Lược Cache-Aside & Chống Cache Stampede

- **Bài toán**: Khi 1 cache key quan trọng bị hết hạn (expired), hàng nghìn request đồng thời ập vào DB để query lại cùng một dữ liệu, làm sập Database.
- **Giải pháp**:
  - Dùng `SemaphoreSlim` (cho single-instance) hoặc Distributed Lock để chỉ cho phép **1 request duy nhất** được quyền truy vấn DB và tái tạo Cache; các request khác chờ nhận kết quả từ request đó.

---

## 6. Ma Trận Đánh Giá Đánh Đổi (Trade-Off Matrix)

Khi đưa ra phương án thiết kế cho người dùng, Agent cần lập bảng so sánh theo 4 tiêu chí:

| Phương án                      | Tính Nhất Quán (Consistency)     | Độ Trễ (Latency)           | Độ Phức Tạp Triển Khai          | Rủi Ro Vận Hành               |
| --------------------------------- | ----------------------------------- | ----------------------------- | ------------------------------------ | -------------------------------- |
| **A: Direct HTTP Call**     | Kém (dễ lỗi khi downstream sập) | Thấp nhất                   | Rất đơn giản                     | Rủi ro cascade failure cao      |
| **B: Transactional Outbox** | Rất cao (Đảm bảo At-least-once) | Trung bình (Bất đồng bộ) | Trung bình (Cần background worker) | Cần giám sát bảng Outbox     |
| **C: Distributed Lock**     | Tuyệt đối                        | Tăng nhẹ (chờ lock)        | Cao (Cần Redis cluster)             | Nguy cơ deadlock nếu quên TTL |

---

## 7. Chiến Lược Chia Nhỏ Task Thực Thi (Phased Task Breakdown)

Khi một giải pháp liên quan đến nhiều tầng, bắt buộc phải chia nhỏ theo trình tự an toàn sau:

```text
Phase 1: Database & Model (Schema, Migration note, Base Entity)
   └── Đảm bảo model dữ liệu toàn vẹn trước khi code logic.

Phase 2: Repository & Data Access (Query, Index, Projection)
   └── Đảm bảo query tối ưu và có AsNoTracking/ProjectTo.

Phase 3: Core Service & Business Invariants
   └── Viết nghiệp vụ cốt lõi kèm 3-4 bài Unit Test Invariant/Inversion.

Phase 4: API Endpoint & Contract Validation
   └── Xây dựng Controller, Request Validator, Response Wrapper.

Phase 5: Background Jobs / Integration & Cache
   └── Kết nối Outbox Worker, Distributed Lock, Cache Invalidation.
```

---

## 8. Ma Trận Giải Pháp Theo Quy Mô (Scale-Aware Pragmatic Architecture)

Khi chọn phương án kỹ thuật, cấm dùng giải pháp phân tán phức tạp cho dự án quy mô vừa và nhỏ.

### 8.1. Ma Trận Đối Chiếu Theo Quy Mô

| Tác Vụ Kỹ Thuật | Dự Án Nhỏ & Vừa (Thực Dụng, Dễ Vận Hành) | Dự Án Lớn / Tải Cực Cao (Phân Tán Sâu) |
|---|---|---|
| **Đồng bộ Asset (Media, File)** | Asset độc lập: Upload S3/DB cấp Id; không map Device lúc sync. | Edge CDN P2P Pre-distribution về gateway thiết bị. |
| **Giao tiếp giữa 2 dịch vụ** | REST API đồng bộ có `Idempotency-Key` + Bảng Inbox lọc trùng. | Transactional Outbox + Event Broker (Kafka / RabbitMQ). |
| **Xóa / Cập nhật tập lớn** | `ExecuteDeleteAsync` / `ExecuteUpdateAsync` set-based 1 lệnh SQL. | Table Partition Drop hoặc Job ngầm chia Chunk hàng đêm. |
| **Phân trang dữ liệu lớn** | Seek / Keyset Pagination (`WHERE Id > @lastSeenId`). | Elasticsearch cluster hoặc Read Replica chuyên biệt. |
| **Hoán đổi vị trí có Unique Key** | Đổi sang trạng thái tạm trung gian trước khi gán vị trí mới. | Two-Phase Slot Relocation Planner tính bù trừ ma trận. |

### 8.2. Ngưỡng Phân Loại Quy Mô Dữ Liệu Tự Động (Auto-Scale Thresholds)
Nếu người dùng không nêu rõ số lượng bản ghi, áp dụng ngưỡng mặc định sau:
1. **Dưới 100 bản ghi**: Xử lý trực tiếp trong bộ nhớ (In-Memory). Dùng `AddAsync` / `Update` thông thường.
2. **Từ 100 đến 5.000 bản ghi**: Bắt buộc dùng `ExecuteDeleteAsync` hoặc `ExecuteUpdateAsync`. Không nạp vào Change Tracker.
3. **Trên 5.000 bản ghi**: Bắt buộc chia lô tuần tự (`Chunk(128)`). Đẩy sang Background Job kèm theo Cursor Pagination.

### 8.3. Sơ Đồ Luồng Đồng Bộ Asset Độc Lập Chuẩn
Tách vòng đời Asset tĩnh khỏi kế hoạch phát sóng thiết bị:

```text
[Pha 1: Tải & Duyệt Asset]
Client ──> Upload File ──> Lưu S3 & DB ──> Cấp AssetId duy nhất ──> Trả kết quả (Xong)
(Hoàn toàn không biết và không gắn với bất kỳ Thiết bị nào)

[Pha 2: Lập Kế Hoạch Phát Sóng (Schedule)]
Admin ──> Tạo Campaign ──> Gán Schedule (DeviceA, 08:00 - 08:08, AssetId) ──> Lưu DB
DeviceA ──> Kéo Schedule về ──> Thấy AssetId chưa có trong ổ cứng ──> Tải từ S3 về phát
```

### 8.4. Hoán Đổi Vị Trí An Toàn Cho Khóa Unique (Two-Step Slot Swap)
Khi cần hoán đổi vị trí giữa Slot A và Slot B mà cột có ràng buộc Unique Index:
- **Bước 1 (Đưa về trạng thái đệm)**: Đặt `TargetSlotId = NULL` hoặc gán sang ID tạm âm (`-1`).
- **Bước 2 (Gán vị trí thật)**: Cập nhật vị trí mới cho cả hai bản ghi.
- Cách làm này giúp dự án vừa và nhỏ tránh hoàn toàn lỗi `23505 Unique Violation` mà không cần viết thuật toán phức tạp.

---

## 9. Mẫu Tài Liệu Thiết Kế (Solution Design Summary)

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

## Done when:

- Giải pháp kiến trúc giải quyết trọn vẹn rủi ro, có mã nguồn minh họa và ma trận trade-off rõ ràng.

## Next step:

- Chuyển sang `flow-task-breakdown`, `flow-plan-output` hoặc bắt tay vào implement sau khi người dùng duyệt phương án.
