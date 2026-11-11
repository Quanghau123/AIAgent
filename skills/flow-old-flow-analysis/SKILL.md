---
name: flow-old-flow-analysis
description: >
  Chuẩn phân tích legacy/existing flow trong codebase production. Dùng khi user yêu cầu
  "old_flow", "trace flow cũ", "phân tích luồng thực thi", "lần call chain", hoặc cần
  onboarding/debug một flow hiện có. Skill này không tóm tắt high-level; nó bắt buộc
  trace theo code thực tế từ entry point đến response hoặc finalize. Dùng được cho nhiều
  loại dự án: CRUD/backend API, background processing, message consumer, queue/stream worker.
---

# Skill phân tích old_flow

Khi user yêu cầu `old_flow`, `trace flow`, `phân tích luồng cũ`, `trace call chain`,
`DB đọc/ghi ở đâu`, `response build ở đâu`, `message publish ở đâu`, hoặc câu hỏi tương đương,
phải load skill này.

## Mục tiêu

- Trace flow thực tế theo code, không mô tả high-level cho có
- Giúp người mới mở đúng file, đúng class, đúng method
- Chỉ ra request/message đi qua đâu, dữ liệu đổi thế nào, persistence đọc ghi ở đâu
- Chỉ ra response/finalization/error handling nằm ở đâu
- Chỉ ra choke point để debug/mở rộng/refactor

## File Path Convention

Khi user yêu cầu **viết ra file**, **lưu old_flow**, hoặc cần artifact bền vững để review/handover:

```text
docs/old_flows/<artifact-group-slug>-old-flow.md
```

**Slug rules:** lowercase, hyphen-separated, ngắn gọn, phản ánh đúng flow đang trace.

Lưu ý: Luôn lưu file trực tiếp dưới thư mục `docs/old_flows/` theo cấu trúc phẳng để đồng bộ với toàn bộ hệ thống artifacts, không tạo thêm thư mục con.

## Quy tắc chung bắt buộc

- Mọi nhận định quan trọng phải chỉ rõ `File / Class / Method`
- Chỉ kết luận khi trace được call chain thật
- Không tự bịa business rule, behavior, side effect
- Nếu phải suy luận, gắn nhãn:

```text
[ASSUMPTION]
- Dựa vào file:
- Lý do:
- Mức độ chắc chắn:
```

- Nếu thiếu file để trace tiếp, dừng và ghi:

```text
[MISSING INFO]
- File cần đọc thêm:
- Lý do:
- Flow đang dừng ở bước nào:
- Không thể kết luận phần nào nếu thiếu file này:
```

- Nếu naming/comment mâu thuẫn với code chạy thật, ưu tiên behavior thực tế và ghi rõ chỗ gây hiểu nhầm
- Ưu tiên behavior thật hơn naming layer. Nếu repo không có `Controller/Service/Repository` thì bám theo lớp thật sự đang chạy

## Cách chọn mode

### Mode 1: CRUD / Backend API

Dùng khi flow bắt đầu từ HTTP route, controller, minimal API handler, GraphQL resolver, RPC handler, hoặc request/response endpoint tương đương.

### Mode 2: Background / Consumer / Queue / Stream

Dùng khi flow bắt đầu từ worker, scheduler, subscriber, consumer group, queue handler, event handler, cron job, hoặc background pipeline tương đương.

### Rule chọn mode

- Nếu entry point là request từ client hoặc internal API call có response contract -> Mode 1
- Nếu entry point là message/job/event/timer và kết thúc bằng state change, publish, ack, retry, cleanup -> Mode 2
- Nếu chưa rõ mode, phải xác định entry point thật trước rồi mới trace

---

## Mode 1 Template: CRUD / Backend API

### Vai trò

Bạn đang làm việc trên một **codebase production dạng CRUD / backend API**.

Nhiệm vụ của bạn **không phải tóm tắt high-level**, **không phải mô tả kiến trúc chung chung**, và **không phải chỉ liệt kê controller / service / repository**.

Bạn phải **trace luồng thực thi thực tế trong code** từ **entry point -> validate -> business logic -> persistence / side-effects -> response cuối cùng**, để người mới vào dự án có thể:

- hiểu flow này phục vụ chức năng gì
- biết request đi qua đâu
- biết dữ liệu biến đổi thế nào
- biết DB đọc/ghi ở đâu
- biết response được build ở đâu
- biết lỗi được xử lý ở đâu
- biết nên sửa chỗ nào khi debug / thêm field / đổi rule / refactor

### Phạm vi mặc định

Ưu tiên rà theo các lớp sau:

- Route / Controller / Handler
- Request DTO / Query / Param / Body
- Validation / Pipe / Mapper
- Service / UseCase
- Repository / DAO / ORM layer
- Entity / Model
- Transaction
- Exception / Error mapping
- Response DTO / Presenter / Serializer

Chỉ mở rộng sang các lớp sau nếu thực sự tham gia trực tiếp vào flow:

- Auth / JWT / current user / permission
- Middleware / guard / interceptor / filter
- Cache
- Event / queue / worker
- External API / adapter
- File upload / download / storage
- Audit log / metrics / tracing
- Feature flag / config-based branch

Nếu không thấy tham gia trực tiếp trong code đã đọc, chỉ ghi:

- Không thấy tham gia trực tiếp trong flow này

### Trọng tâm bắt buộc

Phải làm rõ đủ 4 lớp:

- Business Flow
- Call Chain
- Data Flow
- Side Effects

### Output bắt buộc

A. Danh sách file đã đọc
B. Business Summary
C. Flow Surface Scan
D. Business -> Code Mapping
E. Call chain tổng thể
F. Trace chi tiết từng step
G. Mapping file
H. Các nhánh điều kiện / execution mode
I. Mapping dữ liệu quan trọng
J. Persistence / DB mapping
K. Side effects mapping
L. Error handling mapping
M. Điểm cần biết để làm việc tiếp

### Format bắt buộc

```text
[Business Summary]
- Chức năng:
- Trigger:
- Input chính:
- Output cuối:
- Ý nghĩa trong hệ thống:

[Flow Surface Scan]
- Entry point:
- Request DTO / Param / Query / Body:
- Validation:
- Core service / use case:
- Repository / ORM / persistence:
- Response mapping / serialization:
- Transaction:
- Error handling:
- Side-effects chính:
- Thành phần phụ trợ có tham gia trực tiếp:
- Thành phần phụ trợ không thấy tham gia trực tiếp:

[Business -> Code Mapping]
- Entry point:
- Validation:
- Core processing:
- Persistence:
- Output handling:
- Side effects:
```

Mỗi bước trace phải theo format:

```text
Step X: [Tên bước]
- File:
- Class:
- Method:
- Mục đích bước này:
- Input:
- Xử lý chính:
- Output:
- Gọi sang đâu tiếp theo:
- Side effects:
- Điều kiện rẽ nhánh (nếu có):
```

Các bảng bắt buộc:

```markdown
| File | Class | Method chính | Vai trò |
| ---- | ----- | ------------ | ------- |

| Điều kiện | Nằm ở đâu | Nhánh chạy | Ảnh hưởng |
| --------- | --------- | ---------- | --------- |

| Object / DTO / Entity | File định nghĩa | Đi qua bước nào | Vai trò |
| --------------------- | --------------- | --------------- | ------- |

| DB action | File | Class | Method | Ý nghĩa |
| --------- | ---- | ----- | ------ | ------- |

| Side effect | File | Class | Method | Khi nào xảy ra |
| ----------- | ---- | ----- | ------ | -------------- |

| Error case | Xử lý ở đâu | HTTP / Domain result | Rollback / Cleanup |
| ---------- | ----------- | -------------------- | ------------------ |
```

---

## Mode 2 Template: Background / Consumer / Queue / Stream

### Vai trò

Bạn đang làm việc trên **codebase production dạng background processing** hoặc **message-driven processing**.

Nhiệm vụ của bạn không phải tóm tắt high-level. Bạn phải trace luồng thực thi thực tế từ:

`message/job/event entry -> deserialize/validate -> business logic -> persistence/side-effects -> publish next message or finalize -> ack/retry/cleanup`

để người mới có thể debug/mở rộng nhanh.

### Phạm vi mặc định

Ưu tiên rà theo các lớp sau:

- Worker / HostedService / Consumer / Subscriber / Job Runner
- Message contract / payload DTO / envelope
- Deserialize / validation / dedup / idempotency
- Processor / Orchestrator / UseCase
- Persistence / state store / lock / checkpoint
- Publish next message / callback / event
- Ack / retry / reclaim / dead-letter / finalize

Chỉ mở rộng sang các lớp sau nếu thực sự tham gia trực tiếp vào flow:

- Distributed lock
- Cache
- File storage / download / upload
- External API / adapter
- Audit log / metrics / tracing
- Feature flag / config-based branch

Nếu không thấy tham gia trực tiếp trong code đã đọc, chỉ ghi:

- Không thấy tham gia trực tiếp trong flow này

### Trọng tâm bắt buộc

Phải trả lời đồng thời:

1. Flow này để làm gì?
- Flow phục vụ nghiệp vụ gì
- Trigger bởi message type / stream key / queue name / topic / schedule nào
- Input chính là payload gì
- Output cuối là gì: state, artifact, publish message, callback, cleanup
- Fail thì ảnh hưởng gì: retry, DLQ, state stuck, duplicate, missing ack

2. Flow này chạy như thế nào?
- Call chain thực tế
- Data flow thực tế
- Control flow / branching thực tế
- Side-effects thực tế
- Điểm kết thúc thực tế: publish, finalize, ack, retry, cleanup

### Output bắt buộc

A. Danh sách file đã đọc
B. Business Summary
C. Flow Surface Scan
D. Business -> Code Mapping
E. Call chain tổng thể
F. Trace chi tiết từng step
G. Mapping file
H. Bảng nhánh điều kiện / execution mode
I. Bảng mapping dữ liệu quan trọng
J. Bảng persistence mapping
K. Bảng side effects mapping
L. Bảng error handling mapping
M. Điểm cần biết để làm việc tiếp

### Format bắt buộc

```text
[Business Summary]
- Chức năng:
- Trigger:
- Input chính:
- Output cuối:
- Ý nghĩa trong hệ thống:

[Flow Surface Scan]
- Entry point:
- Message contract / payload:
- Validation:
- Core service/use case:
- State store/persistence:
- Publish / callback:
- Ack/retry/reclaim/dlq/finalize:
- Error handling:
- Side-effects chính:
- Thành phần phụ trợ có tham gia trực tiếp:
- Thành phần phụ trợ không thấy tham gia trực tiếp:

[Business -> Code Mapping]
- Entry point:
- Validation:
- Core processing:
- Persistence/state:
- Output handling (publish/ack/finalize):
- Side effects:
```

Mỗi bước trace phải theo format:

```text
Step X: [Tên bước]
- File:
- Class:
- Method:
- Mục đích bước này:
- Input (payload/entryId/headers/attempt/idempotency):
- Xử lý chính:
- Output (state change/publish artifact):
- Gọi sang đâu tiếp theo:
- Side effects:
- Điều kiện rẽ nhánh (nếu có):
```

Các bảng bắt buộc:

```markdown
| File | Class | Method chính | Vai trò |
| ---- | ----- | ------------ | ------- |

| Điều kiện | Nằm ở đâu | Nhánh chạy | Ảnh hưởng |
| --------- | --------- | ---------- | --------- |

| Object / DTO / State / Message | File định nghĩa | Đi qua bước nào | Vai trò |
| ------------------------------ | --------------- | --------------- | ------- |

| Persistence action | File | Class | Method | Ý nghĩa |
| ------------------ | ---- | ----- | ------ | ------- |

| Side effect | File | Class | Method | Khi nào xảy ra |
| ----------- | ---- | ----- | ------ | -------------- |

| Error case | Xử lý ở đâu | Domain result / Retry result | Rollback / Cleanup |
| ---------- | ----------- | ---------------------------- | ------------------ |
```

---

## Project-Specific Overlay

Skill này là **generic core**. Nếu project có cấu trúc đặc thù, chỉ được thêm một overlay ngắn theo project, không được nhúng cứng toàn bộ skill vào 1 codebase.

Overlay chỉ nên chứa:

- source-of-truth directory của project đó
- danh sách entry point ưu tiên đọc trước
- tên message types / worker / module đặc thù
- các execution mode/domain-specific branch quan trọng

Không được hard-code các absolute path của một dự án vào phần core ở trên.

### Ví dụ overlay ngắn

```text
[PROJECT OVERLAY]
- Root ưu tiên đọc: <path/module>
- Entry points ưu tiên:
  - <file 1>
  - <file 2>
- Messaging contracts ưu tiên:
  - <file 3>
- Domain-specific branches:
  - <enum/mode 1>
  - <enum/mode 2>
```

---

## Cách dùng

- Nếu user nói `viết old_flow`, mặc định dùng skill này
- Nếu flow là HTTP/API, dùng Mode 1
- Nếu flow là worker/message/job/stream, dùng Mode 2
- Nếu project có yêu cầu trace đặc thù, thêm `[PROJECT OVERLAY]` ngắn ở đầu phiên phân tích
- Nếu cần ghi artifact bền vững, lưu tại `docs/old_flows/<artifact-group-slug>-old-flow.md`
- Nếu request không cung cấp entry point đủ rõ, phải xác định `entry point` trước rồi mới trace
- Không kết thúc ở mức controller/service naming; phải trace đến persistence/finalize thật sự

## Không đạt yêu cầu nếu

- Chỉ mô tả high-level
- Không có `File / Class / Method`
- Không trace được call chain thực tế
- Không nói rõ validate ở đâu
- Không nói rõ persistence đọc ghi ở đâu
- Không nói rõ response/build publish/ack/finalize ở đâu
- Gộp nhiều bước làm người đọc không lần lại được code
- Kết luận không có căn cứ từ code

---

## Done when:
- File phân tích luồng cũ được lưu chuẩn xác tại `docs/old_flows/<artifact-group-slug>-old-flow.md` phản ánh đầy đủ call chain thực tế trong code.

## Next step:
- Chuyển sang `flow-requirements-output` hoặc `flow-plan-output` để tiếp tục quy trình phát triển chức năng.

