# Old Flow Template

## File Naming

Mọi artifact liên quan cùng một chức năng phải dùng chung `artifact-group-slug` ở đầu tên file. Xem `docs/ARTIFACT_NAMING.md`.

```text
docs/old_flows/<PROJECT_KEY>/<artifact-group-slug>-old-flow.md
```

---
# <Tên flow / old flow title>

**Ngày tạo:** <YYYY-MM-DD>  
**Artifact group slug:** <artifact-group-slug>  
**Tác giả:** <Old Flow Analyst>  
**Trạng thái:** Draft | Reviewed | Updated  
**Flow type:** CRUD/API | Background/Consumer/Queue/Stream  
**Module/Area liên quan:** <Module/Feature/Business area>  
**Entry point gốc:** <Route/Controller method | Worker/Consumer method | Scheduler/Handler>  
**Nguồn yêu cầu:** <ticket/link/user request nếu có>  

---

## A. Danh sách file đã đọc

- <path 1>
- <path 2>
- <path 3>

---

## B. Business Summary

[Business Summary]

- Chức năng:
- Trigger:
- Input chính:
- Output cuối:
- Ý nghĩa trong hệ thống:

---

## C. Flow Surface Scan

[Flow Surface Scan]

- Entry point:
- Request DTO / Param / Query / Body / Message payload:
- Validation:
- Core service / use case:
- Repository / ORM / persistence / state store:
- Response mapping / serialization / publish / finalize:
- Transaction / ack / retry:
- Error handling:
- Side-effects chính:
- Thành phần phụ trợ có tham gia trực tiếp:
- Thành phần phụ trợ không thấy tham gia trực tiếp:

---

## D. Business -> Code Mapping

[Business -> Code Mapping]

- Entry point:
- Validation:
- Core processing:
- Persistence:
- Output handling:
- Side effects:

---

## E. Call chain tổng thể

```text
<Entry point>
-> <Validation>
-> <Core service / use case>
-> <Repository / persistence / state>
-> <Response mapper / publish / finalize>
```

---

## F. Trace chi tiết từng step

Step 1: [Tên bước]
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

---

## G. Mapping file

| File | Class | Method chính | Vai trò |
| ---- | ----- | ------------ | ------- |
| <file> | <class> | <method> | <vai trò> |

---

## H. Các nhánh điều kiện / execution mode

| Điều kiện | Nằm ở đâu | Nhánh chạy | Ảnh hưởng |
| --------- | --------- | ---------- | --------- |
| <condition> | <file/class/method> | <branch> | <impact> |

---

## I. Mapping dữ liệu quan trọng

| Object / DTO / Entity / Message / State | File định nghĩa | Đi qua bước nào | Vai trò |
| --------------------------------------- | --------------- | --------------- | ------- |
| <object> | <file> | <steps> | <role> |

---

## J. Persistence mapping

| Persistence action | File | Class | Method | Ý nghĩa |
| ------------------ | ---- | ----- | ------ | ------- |
| <read/write/update/publish/ack> | <file> | <class> | <method> | <meaning> |

---

## K. Side effects mapping

| Side effect | File | Class | Method | Khi nào xảy ra |
| ----------- | ---- | ----- | ------ | -------------- |
| <effect> | <file> | <class> | <method> | <timing> |

---

## L. Error handling mapping

| Error case | Xử lý ở đâu | HTTP / Domain result / Retry result | Rollback / Cleanup |
| ---------- | ----------- | ----------------------------------- | ------------------ |
| <error> | <location> | <result> | <cleanup> |

---

## M. Điểm cần biết để làm việc tiếp

- Muốn debug thì vào đâu trước:
- Muốn thêm field thì sửa đâu:
- Muốn đổi validation thì sửa đâu:
- Muốn đổi business rule thì sửa đâu:
- Muốn đổi query / persistence thì sửa đâu:
- Muốn đổi response / publish / finalize thì sửa đâu:
- Choke point của flow:
