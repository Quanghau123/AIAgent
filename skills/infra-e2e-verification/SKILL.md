---
name: infra-e2e-verification
description: "Quy trình kiểm thử E2E thực chiến cho backend có Database, Redis Streams, Background Workers, Message Brokers và thu thập bằng chứng trực quan. Dùng khi cần tái hiện bug production trên dữ liệu clone cô lập, xác minh sửa lỗi Before/After, kiểm thử hồi quy đa nhánh kèm Feature Flag, hoặc xuất bằng chứng kiểm thử."
---

# Backend E2E Verification & Evidence Playbook

Skill này chuẩn hóa quy trình kiểm thử End-to-End (E2E) cho các hệ thống backend hướng sự kiện / đa nguồn dữ liệu (ASP.NET Core, PostgreSQL/SQL Server, Redis Streams/Queue, Background Workers, MQTT/External Brokers).

> **Liên kết nơ-ron:** Skill này thực thi **Gate 2 — Cấp độ Live E2E / Integration** trong `skills/aiagent-test-crafting/SKILL.md`. Khi thay đổi chạm tới Worker, Consumer, Stream/Queue, Query Filter phức tạp, Feature Flag hoặc tái hiện bug production, **tuyệt đối không** dùng Unit Test mock/in-memory để thay thế cho bài kiểm chứng E2E trên hạ tầng thật cô lập.

---

## 1. Nguyên Tắc Bất Di Bất Dịch (Non-Negotiables)

1. **Cách ly 100% khỏi môi trường dùng chung:** Không bao giờ chạy E2E trực tiếp trên DB clone gốc, Redis prefix đang dùng chung, hoặc Elasticsearch/MQTT dev dùng chung.
2. **Không sửa config trong repo để test:** Tuyệt đối không chỉnh `appsettings*.json` hay file cấu hình tracked để trỏ vào DB/Redis test. Truyền toàn bộ override qua **Environment Variables** (`ConnectionStrings__...`, `RedisStreams__Prefix`, `RedisStreams__Group`, `CacheSettings__InstanceName`, `FeatureFlags__...`, `ASPNETCORE_URLS`).
3. **Không giả mạo auth / bypass SSO:** Nếu giao diện UI bị khóa bởi SSO ngoài hoặc quyền hạn đặc biệt, **cấm** forge JWT, **cấm** tắt middleware auth trong code. Chuyển sang xác minh tầng API/Worker trực tiếp + đối chiếu DB/Log + dựng báo cáo HTML tổng hợp từ dữ liệu JSON thật để chụp ảnh bằng trình duyệt.
4. **Không để rác trong repository:** Toàn bộ script chạy E2E, console harness tạm, JSON/HTML kết quả và ảnh chụp phải đặt ở thư mục `scratch/` hoặc thư mục artifact bên ngoài repo. Kiểm tra `git status -s` sạch trước khi kết thúc.
5. **Đối chiếu 3 nguồn độc lập (3-Way Truth Check):** Một case E2E chỉ được tính **PASS** khi khớp đồng thời cả 3 nguồn:
   - **(a) Output Stream / API Response**: Status, payload, không nuốt `ErrorMessage`.
   - **(b) Dữ liệu đã commit trong DB thật**: Giá trị, thời gian, quan hệ `TenantId`/`FacilityId`/`CreatorId` thực tế, và query filter đọc lại (`GetAsync`) không ẩn nhầm bản ghi.
   - **(c) Server Log**: Không có exception, retry storm, hay warning fallback ngầm.

---

## 2. Quy Trình E2E Thực Chiến 6 Bước

### Bước 1: Chuẩn Bị Môi Trường Cô Lập & Quản Lý Vòng Đời Phụ Thuộc

1. **Tách DB theo từng pha kiểm chứng:**
   - Clone DB nguồn (hoặc seed baseline) thành 2 DB độc lập: `<app>_e2e_baseline` (tái hiện lỗi trước sửa) và `<app>_e2e_fix` (xác minh sau sửa).
   - Nếu DB clone từ schema cũ, bật auto-migration qua env var (ví dụ `Database__UseAutoMigration=true`) để xác nhận migration/schema mới chạy sạch trên dữ liệu thật.
2. **Tách namespace cho Redis / Cache / Consumer Group:**
   - Truyền prefix và consumer group riêng cho từng pha qua env vars (`e2e_baseline:`, `e2e_fix:`).
3. **Phân biệt thành phần chạy Local Broker thật vs Stub ranh giới ngoài:**

#### ❌ BAD PATTERN: Tắt mù quáng flag hạ tầng hoặc để bắn thẳng sang môi trường dùng chung
```json
// SAI 1: Sửa thẳng appsettings.Development.json trong repo
// SAI 2: Tắt IsEnabled=false cho MQTT dù nghiệp vụ ApproveAsync gọi PublishAsync
// -> Worker chết hoặc lỗi ngay ở StartAsync / PublishAsync!
// SAI 3: Để nguyên Elasticsearch dev URL -> Bơm dữ liệu test rác lên search dev dùng chung.
```

#### ✅ GOOD PATTERN: Override Env Vars + Local Broker vs Outer Wrapper Stub
```powershell
# Truyền cô lập hoàn toàn qua Environment Variables của tiến trình test
$env:ConnectionStrings__DefaultConnection = "Host=127.0.0.1;Database=app_e2e_fix;Username=..."
$env:RedisStreams__Prefix = "e2e_fix:"
$env:RedisStreams__Group = "backend-e2e-fix"
$env:CacheSettings__InstanceName = "e2e_fix:"
$env:MqttSettings__Host = "127.0.0.1"
$env:MqttSettings__Port = "1883"
$env:MqttSettings__ClientId = "app-e2e-fix"
$env:ASPNETCORE_URLS = "http://127.0.0.1:5075"
```
- **Hạ tầng có vòng đời `StartAsync` / `PublishAsync` (MQTT, RabbitMQ, Redis):** Trỏ sang broker local thật với `Prefix`/`ClientId` riêng thay vì tắt `IsEnabled=false`.
- **Dịch vụ ngoài không có local và dễ ghi bẩn môi trường chung (như Elasticsearch dev, SMS/Payment gateway thật):** Giữ nguyên toàn bộ luồng DB/Repository/Mapper/Validator thật, chỉ đăng ký stub/no-op ở **lớp wrapper/publisher ngoài cùng** trong harness kiểm thử (và ghi rõ giới hạn này trong report).

---

### Bước 2: Tái Hiện Lỗi Trước Khi Sửa (Before Baseline)

Trước khi chạy kiểm chứng bản sửa:
1. Chọn **dữ liệu thật** trong DB clone (entity đang active, user/organization/facility khớp khóa ngoại và quy tắc lọc dữ liệu hiện hành — không dùng GUID ngẫu nhiên không tồn tại trong bảng nội bộ).
2. Bắn đúng loại message hoặc HTTP request theo luồng production (ví dụ `XADD` vào Redis stream để worker tự consume, xử lý transaction và approve).
3. Lưu lại baseline **Before**: input gửi vào, giá trị lưu DB thực tế, response/stream output, và dòng log warning/exception phát sinh.

---

### Bước 3: Kiểm Soát Trạng Thái & Chống Race Condition Trên Stream/Queue

#### Bẫy 1: Stale Pending Drain Bug (Tồn đọng từ lần chạy trước)
Nếu server/worker khởi động **trước** khi script dọn Redis/DB, worker có thể tiêu thụ nốt pending entry từ lần chạy lỗi trước và ghi vào DB đúng lúc script tưởng DB đã sạch $\rightarrow$ khiến lượt test mới fail oan vì dữ liệu ma.
- **Cách chặn:** Luôn dọn DB + Stream **trước** khi bật worker (hoặc xác nhận `XPENDING` của consumer group bằng `0` trước khi bắt đầu lượt mới).
- **Lệnh dọn stream an toàn:** Dùng `XTRIM <stream-key> MAXLEN 0` thay vì `DEL <stream-key>`. Lệnh `DEL` xóa mất key stream sẽ làm vỡ consumer group đang giữ `XREADGROUP` và gây lỗi `NOGROUP`.

#### Bẫy 2: Chờ theo `XLEN` hoặc `sleep` cứng
Không bao giờ dùng `sleep(5)` hay đếm `XLEN >= N` để kết luận worker đã xử lý xong (vì message cũ hoặc message lỗi chen ngang làm lệch số đếm, dẫn đến đọc thiếu kết quả của message cuối).
- **Cách chuẩn:** Chờ theo **tập định danh `IdempotencyKey` / `CorrelationId`** của riêng lượt chạy hiện tại cho tới khi 100% key xuất hiện ở stream/table đầu ra (kèm timeout rõ ràng). Đọc đầy đủ các trường lỗi (`Status`, `Message`, `ErrorMessage`, `error`).

```python
# GOOD: Poll output stream by exact correlation/idempotency keys of current run
expected_keys = {item["idempotencyKey"] for item in dispatched_items}
seen = {}
deadline = time.monotonic() + 30.0

while time.monotonic() < deadline and not expected_keys.issubset(seen.keys()):
    entries = redis_client.xrange(output_stream, "-", "+")
    for entry_id, fields in entries:
        key = fields.get("IdempotencyKey")
        if key in expected_keys:
            seen[key] = {
                "status": fields.get("Status"),
                "error": fields.get("ErrorMessage") or fields.get("Message"),
            }
    if not expected_keys.issubset(seen.keys()):
        time.sleep(0.25)

assert expected_keys.issubset(seen.keys()), f"Missing keys: {expected_keys - seen.keys()}"
```

#### Bẫy 3: Dữ liệu rác tích lũy qua nhiều lượt chạy
Gắn tiền tố/tag nhận diện cho dữ liệu test tạm (ví dụ `[E2E_SUITE]`) và chạy script cleanup **cả trước và sau** mỗi lượt chạy suite.

---

### Bước 4: Ma Trận Hồi Quy Toàn Nhánh & Feature Flag Symmetry

Khi verify một bản sửa lỗi hoặc feature nhánh mới trên DB + Service thật, ngoài happy path ban đầu, bắt buộc liệt kê **toàn bộ các thay đổi/commit trong cùng nhánh/PR** và kiểm thử đủ 5 nhóm sau:

1. **Happy Path đã sửa (Before $\rightarrow$ After):** Chạy lại đúng kịch bản tái hiện ở Bước 2; xác nhận 100% bản ghi đạt trạng thái kỳ vọng và log cảnh báo cũ bằng `0`.
2. **Same-Source / Same-Tier Guard:** Chứng minh bản vá không làm thủng các luật chặn trùng hợp lệ cùng nguồn hoặc cùng cấp độ (ví dụ `SourceA Tier 1 vs SourceA Tier 1`, `SourceB Tier 2 vs SourceB Tier 2`).
3. **Symmetry & Feature Flag Toggle (`true` vs `false`):**
   - Test **cả 2 chiều tương tác** (`SourceA -> SourceB` và `SourceB -> SourceA`).
   - Test dưới **cả 2 trạng thái cờ** (`FeatureFlag = true` và `FeatureFlag = false`), bao gồm edge case khi tắt cờ mà tài nguyên/khung giờ đã kín 100% (phải từ chối sạch, không rơi vào vòng lặp hay lưu lệch).
4. **Boundary / Edge Cases:** Chạm biên khít tuyệt đối (`22:00–22:30` và `22:30–23:00` $\rightarrow$ hợp lệ) đối chiếu với chớm 1 giây (`22:29:59–23:00:00` $\rightarrow$ chặn), và kiểm tra trên payload chi tiết theo từng khung nhỏ.
5. **Query Filters, Response DTO & Batch Fault Handling:**
   - Kiểm tra API/Service đọc dữ liệu (`GetAsync`, `InspectConflictAsync`) có lọc đúng theo `ApplyFilter` / `Source` / `Tier` không, tránh trường hợp DB đã lưu nhưng API đọc bị filter ẩn mất.
   - Với xử lý batch: test cả **Mixed Batch** (item stale/invalid lẫn item sống $\rightarrow$ lọc bỏ item hỏng, giữ item sống) và **All-Stale Batch** (toàn bộ hỏng $\rightarrow$ ném đúng `BadRequestException` / lỗi domain chuẩn).

---

### Bước 5: Thu Thập Bằng Chứng Trực Quan (3-Way Truth Check)

1. **Kết hợp 3 tầng chứng cứ:**
   - Unit/Rule tests nhắm đích (`dotnet test --filter ...` hoặc `dotnet vstest`).
   - Live Worker E2E (đẩy message vào queue/stream thật $\rightarrow$ worker xử lý $\rightarrow$ DB thật).
   - Live Service Suite trên DB thật (cover toàn bộ ma trận ở Bước 4).
2. **Xuất báo cáo trực quan trong `scratch/`:**
   - Lưu kết quả đối chiếu DB + Stream + Server Log thành file JSON trong `scratch/`, render ra trang HTML tổng hợp (timeline Before/After, bảng từng bản ghi DB thật, ma trận Pass/Fail, đoạn log server).
   - Serve trang HTML qua HTTP local tạm (`127.0.0.1:<port>`) và dùng trình duyệt thật (`browser` subagent) chụp ảnh từng phần + chụp giao diện live của server đang test (ví dụ Swagger UI `200 OK` hoặc health endpoint).
   - **Luôn đọc lại file ảnh chụp** để kiểm tra số liệu khớp với JSON/DB trước khi đính kèm vào báo cáo hoặc test guide.

---

### Bước 6: Dọn Dẹp Hậu Kiểm (Post-E2E Hygiene Gate)

Trước khi báo cáo kết quả cho người dùng:
1. Tắt toàn bộ daemon/server test, worker và HTTP server tạm; kiểm tra danh sách tác vụ nền (`manage_task list` hoặc process list) không còn tiến trình mồ côi.
2. Kiểm tra `git status -s` và `git diff --check`: đảm bảo **không** sót file script tạm, file cấu hình bị sửa để test, hoặc ảnh chụp trong thư mục repo.

---

## 3. Bảng Tự Kiểm Chất Lượng E2E (Self-Audit Checklist)

- [ ] **Cô lập 100%:** DB riêng, Redis prefix riêng, consumer group riêng; không sửa `appsettings*.json` trong repo?
- [ ] **Vòng đời phụ thuộc:** Đã phân biệt thành phần dùng broker local thật vs thành phần stub tại wrapper ngoài cùng?
- [ ] **Thứ tự Clean:** Đã dọn DB + `XTRIM MAXLEN 0` stream *trước* khi khởi động worker (không `DEL` phá consumer group)?
- [ ] **Correlation Wait:** Đã chờ theo đúng tập `IdempotencyKey`/`CorrelationId` thay vì `XLEN` hay `sleep` cứng?
- [ ] **Ma trận đầy đủ:** Đã test cả 2 chiều đối xứng, cả `Flag = true` và `Flag = false`, Same-source guard, Mixed/All-stale batch, và mọi commit cùng nhánh?
- [ ] **3-Way Truth Check:** Mọi case PASS đều khớp đồng thời Output Stream/API + DB Commit + Server Log?
- [ ] **Hậu kiểm sạch:** Đã tắt hết background tasks tạm, giữ `git status -s` sạch và lưu artifact/script ở `scratch/`?

Done when: Toàn bộ kịch bản Before/After và ma trận hồi quy đã pass qua 3-Way Truth Check trên hạ tầng cô lập, bằng chứng đã được kiểm tra và repo sạch 100%.
## Done when:
- Đã chạy kiểm thử E2E trên môi trường cô lập, đối chiếu đủ 3-Way Truth Check (Stream/API + DB + Log), kiểm tra Feature Flag `true/false` (nếu có) và dọn sạch background tasks/trạng thái tạm.

## Next step:
- Tổng hợp bằng chứng vào `docs/Test/<artifact-group-slug>-test-guide.md` qua `flow-test-guide-output` (hoặc xuất báo cáo trực tiếp trong chat nếu ở chế độ Fast-Track).
