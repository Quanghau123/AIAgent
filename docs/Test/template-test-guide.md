# Test Guide Template

> Copy file này khi tạo test guide/evidence mới. Không sửa trực tiếp template trừ khi muốn đổi chuẩn cho toàn bộ AIAgent.

## File Naming

```text
docs/Test/<project-or-feature>-<phase-or-flow>-test-guide.md
```

Quy tắc:

- Dùng `kebab-case`, không dấu, không khoảng trắng.
- `<project-or-feature>` là slug scope/module/task chính.
- `<phase-or-flow>` là phase, feature action hoặc flow cần verify.
- Nếu đã có test guide cùng scope, cập nhật file đó thay vì tạo bản gần giống.
- Không đặt tên chung như `test.md`, `result.md`, `guide.md`.

---

# Test Guide: <Scope / Feature / Flow>

## Metadata

- **File:** `docs/Test/<project-or-feature>-<phase-or-flow>-test-guide.md`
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
| `TC-002` | `<negative/edge path>` | `<steps>` | `<expected>` | `<actual hoặc Not run>` | `<Pass/Fail/Not run>` | `<HTTP/DB/log/screenshot>` |

## 6. API / Contract Verification

| Endpoint/Contract | Method/Event | Request/Input | Expected Response/Output | Status |
|---|---|---|---|---|
| `<endpoint/event hoặc N/A>` | `<method>` | `<input>` | `<output/status>` | `<Pass/Fail/Not run>` |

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

## 11. Migration / Schema Verification

- **Có đổi schema/entity/ORM config không:** `<Có/Không>`
- **Migration file do agent tạo:** `Không`
- **User cần tự chạy migration:** `<command hoặc N/A>`
- **Verify phụ thuộc migration:** `<Có/Không + chi tiết>`
- **Schema verify steps:** `<steps hoặc N/A>`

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

- [ ] Tên file đúng `docs/Test/<project-or-feature>-<phase-or-flow>-test-guide.md`.
- [ ] Có link BA/requirement/plan/new flow liên quan hoặc `N/A`.
- [ ] Có mục tiêu verify và AC/BR liên quan.
- [ ] Có preconditions/environment.
- [ ] Có seed/mock/stub/test account hoặc `N/A`.
- [ ] Có automated tests hoặc lý do `Not run`.
- [ ] Có manual test cases với expected/actual/status/evidence.
- [ ] Có API/contract verify nếu liên quan.
- [ ] Có database/state verify nếu liên quan.
- [ ] Có mapping/projection verify nếu liên quan.
- [ ] Có permission/security verify nếu liên quan.
- [ ] Có integration/background/retry verify nếu liên quan.
- [ ] Có migration/schema note nếu liên quan.
- [ ] Có commands đã chạy và result summary.
- [ ] Có open issues/follow-up hoặc `N/A`.
