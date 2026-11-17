# Test Guide Template

> Copy file này khi tạo test guide/evidence mới. Không sửa trực tiếp template trừ khi muốn đổi chuẩn cho toàn bộ AIAgent.

## File Naming

Mọi artifact liên quan cùng một chức năng phải dùng chung `artifact-group-slug` ở đầu tên file. Xem `docs/ARTIFACT_NAMING.md`.

```text
docs/Test/<artifact-group-slug>-test-guide.md
```

Ví dụ: `docs/Test/media-owner-create-test-guide.md`.

---

# Test Guide: <Scope / Feature / Flow>

## Metadata

- **File:** `docs/Test/<artifact-group-slug>-test-guide.md`
- **Artifact group slug:** `<artifact-group-slug>`
- **Ngày tạo:** `YYYY-MM-DD`
- **Ngày cập nhật:** `YYYY-MM-DD`
- **Status:** `<Draft / Ready / Partial / Blocked / Verified>`
- **Task/phase:** `<TASK-ID/phase/scope>`
- **Related BA:** `<docs/ba/... hoặc N/A>`
- **Related requirement:** `<docs/requirements/... hoặc N/A>`
- **Related plan:** `<docs/plans/... hoặc N/A>`
- **Related new flow:** `<docs/new_flows/... hoặc N/A>`

## 1. Mục Tiêu Verify

- **Mục tiêu:** `<verify điều gì>`
- **Acceptance criteria liên quan:** `<AC IDs hoặc N/A>`
- **Business rules cần cover:** `<BR IDs hoặc N/A>`
- **Ngoài phạm vi test này:** `<out-of-scope hoặc N/A>`

## 2. Preconditions / Environment

| Điều kiện | Giá trị/cách chuẩn bị | Bắt buộc | Ghi chú |
|---|---|---|---|
| `<env/config/service>` | `<value/setup>` | `<Có/Không>` | `<note>` |

### Environment Isolation & Overrides (Dành cho Live E2E)

| Thành phần | Env Var / Namespace cô lập | Trạng thái (`Local Broker / Clone DB / Outer Stub`) | Ghi chú |
|---|---|---|---|
| `<DB / Redis / Broker / External>` | `<ConnectionStrings__... / RedisStreams__Prefix / ...>` | `<Isolated / Stubbed / N/A>` | `<Không sửa appsettings trong repo>` |

## 3. Test Data / Seed / Mock / Stub

| Loại | Dữ liệu/cấu hình | Cách tạo | Cách cleanup | Ghi chú |
|---|---|---|---|---|
| Seed data | `<data hoặc N/A>` | `<steps>` | `<cleanup>` | `<note>` |
| Mock/stub | `<dependency hoặc N/A>` | `<setup>` | `<cleanup>` | `<limitation>` |
| Test account/role | `<account hoặc N/A>` | `<setup>` | `<cleanup>` | `<permission>` |

## 4. Automated Tests

| Test | Path/Command | Mục tiêu | Kết quả | Evidence |
|---|---|---|---|---|
| `<unit/integration test hoặc N/A>` | `<path/command>` | `<rule/logic>` | `<Pass/Fail/Not run>` | `<output>` |

## 5. Manual Test Cases

| TC ID | Scenario | Steps | Expected Result | Actual Result | Status | Evidence |
|---|---|---|---|---|---|---|
| `TC-001` | `<happy path>` | `<steps>` | `<expected>` | `<actual hoặc Not run>` | `<Pass/Fail/Not run>` | `<HTTP/DB/log/screenshot>` |

## 6. API / Contract Verification

| Endpoint/Contract | Method/Event | Request/Input | Expected Response/Output | Status |
|---|---|---|---|---|
| `<endpoint/event hoặc N/A>` | `<method>` | `<input>` | `<output/status>` | `<Pass/Fail/Not run>` |


### API Compare / Regression Matrix

Dùng khi API mới kế thừa logic/filter/search từ API cũ hoặc cần đối chiếu behavior cũ-vs-mới.

| Case | Old endpoint/input | New endpoint/input | Expected relation | Actual | Status | Evidence |
|---|---|---|---|---|---|---|
| `<case>` | `<method/url/query/body>` | `<method/url/query/body>` | `<same aggregate/same filter/different shape>` | `<actual>` | `<Pass/Fail/Not run>` | `<response/log>` |
## 7. Database / State Verification

| Entity/Table/Store | Before | Action | After expected | Actual | Status |
|---|---|---|---|---|---|
| `<entity/table hoặc N/A>` | `<state>` | `<action>` | `<expected>` | `<actual>` | `<Pass/Fail/Not run>` |

## 8. Mapping / Projection Verification

| Mapping/projection | Convention | Verify step | Status | Ghi chú |
|---|---|---|---|---|
| `<DTO/Response hoặc N/A>` | `<ProjectTo/Select/Mapper/N/A>` | `<compile/query/API>` | `<Pass/Fail/Not run>` | `<note>` |

## 9. Permission / Security Verification

| Case | Actor/role | Expected | Actual | Status |
|---|---|---|---|---|
| `<permission/security case hoặc N/A>` | `<role>` | `<expected>` | `<actual>` | `<Pass/Fail/Not run>` |

## 10. Integration / Background / Retry Verification

| Dependency/job/event | Scenario | Expected | Actual | Status | Limitation |
|---|---|---|---|---|---|
| `<dependency/job hoặc N/A>` | `<scenario>` | `<expected>` | `<actual>` | `<Pass/Fail/Not run>` | `<mock/stub limitation>` |

### E2E 3-Way Truth Check & Feature Flag Matrix (Nếu áp dụng)

| Case / Flag State | Output Stream / API | DB Commit Thực Tế | Server Log | Status |
|---|---|---|---|---|
| `<Before / After / Flag=true / Flag=false / N/A>` | `<status + payload/error>` | `<record/time/tenant khớp>` | `<0 warning/exception>` | `<Pass/Fail/Not run>` |

## 11. Migration / Schema Verification

- **Có đổi schema/entity/ORM config không:** `<Có/Không>`
- **Migration file do agent tạo:** `Không`
- **User cần tự chạy migration:** `<command hoặc N/A>`
- **Verify phụ thuộc migration:** `<Có/Không + chi tiết>`

## 12. Commands Đã Chạy

| Command | Kết quả | Lỗi chính nếu fail | Ghi chú |
|---|---|---|---|
| `<command hoặc Not run>` | `<Pass/Fail/Not run>` | `<error hoặc N/A>` | `<note>` |

## 13. Test Result Summary

- **Overall status:** `<Pass / Partial / Fail / Blocked / Not run>`
- **Passed:** `<count/list>`
- **Failed:** `<count/list>`
- **Not run:** `<count/list + lý do>`
- **Blocker:** `<blocker hoặc N/A>`

## 14. Open Issues / Follow-up

| Issue | Severity | Ảnh hưởng | Cần làm tiếp | Owner |
|---|---|---|---|---|
| `<issue hoặc N/A>` | `<Low/Medium/High>` | `<impact>` | `<next step>` | `<owner>` |

## 15. Checklist Trước Khi Lưu

- [ ] Tên file đúng `docs/Test/<artifact-group-slug>-test-guide.md`.
- [ ] Dùng cùng `artifact-group-slug` với BA/requirement/plan/new_flow/report liên quan.
- [ ] Có expected/actual/status/evidence cho các case đã chạy.
- [ ] Nếu API mới reuse logic API cũ, có compare matrix hoặc ghi rõ lý do không cần.
- [ ] (Nếu có Live E2E) Đã ghi rõ env isolation, 3-Way Truth Check (Stream/API + DB + Log), Feature Flag `true/false`, và đã dọn sạch background tasks / `git status -s`.
- [ ] Có `Not run + lý do` cho các phần chưa chạy.
