# New Flow Template

> Copy file này khi tạo flow mới. Không sửa trực tiếp template trừ khi muốn đổi chuẩn cho toàn bộ AIAgent.

## File Naming

```text
docs/new_flows/<project-or-feature>-<flow-name>-new-flow.md
```

Quy tắc tên file:

- Dùng `kebab-case`, không dấu, không khoảng trắng.
- `<project-or-feature>` là slug scope hoặc module chính.
- `<flow-name>` là hành vi/flow cụ thể, ví dụ `create-order`, `approve-media`, `sync-customer`.
- Nếu đã có file cùng flow, cập nhật file đó thay vì tạo file gần giống.

---

# New Flow: <Tên Flow>

## Metadata

- **File:** `docs/new_flows/<project-or-feature>-<flow-name>-new-flow.md`
- **Ngày tạo:** `YYYY-MM-DD`
- **Ngày cập nhật:** `YYYY-MM-DD`
- **Status:** `<Draft / Partial / Active / Deprecated>`
- **Scope:** `<repo/module/phase/TASK-ID>`
- **Owner/Agent:** `<người hoặc agent tạo>`
- **Nguồn chính:** `<requirement/plan/report/test/code path>`

## 1. Mục Đích Và Phạm Vi

- **Flow này giải quyết việc gì:** `<mô tả ngắn>`
- **Actor/system sử dụng:** `<actor/system>`
- **Trigger chính:** `<endpoint/job/event/manual action>`
- **Kết quả mong đợi:** `<response/state/side effect>`
- **Không thuộc phạm vi:** `<out-of-scope hoặc N/A>`

## 2. Nguồn Và File Liên Quan

| Loại | Path | Vai trò | Đã xác minh |
|---|---|---|---|
| Requirement | `<path hoặc N/A>` | `<nguồn yêu cầu>` | `<Có/Không/Lý do>` |
| Plan | `<path hoặc N/A>` | `<implementation plan>` | `<Có/Không/Lý do>` |
| Controller/Endpoint/Job | `<path hoặc N/A>` | `<entrypoint>` | `<Có/Không/Lý do>` |
| Service/Use case | `<path hoặc N/A>` | `<business logic>` | `<Có/Không/Lý do>` |
| Entity/Model/Table | `<path hoặc N/A>` | `<data model>` | `<Có/Không/Lý do>` |
| Validation/Mapping | `<path hoặc N/A>` | `<rule/DTO/projection>` | `<Có/Không/Lý do>` |
| Test guide/report | `<path hoặc N/A>` | `<verification/status>` | `<Có/Không/Lý do>` |

## 3. Actor, Entrypoint, Permission

| Actor/System | Entry point | Auth/permission | Input chính | Output chính |
|---|---|---|---|---|
| `<actor>` | `<endpoint/job/service/event>` | `<permission/API key/N/A>` | `<request/event>` | `<response/state>` |

## 4. Flow Chính Từng Bước

1. `<Actor/System>` kích hoạt `<entrypoint>` với `<input>`.
2. `<Controller/Job/Consumer>` bind/validate input.
3. `<Validator/Guard>` kiểm tra `<input/business rule>`.
4. `<Service/Use case>` xử lý `<business logic>`.
5. `<Repository/DbContext/Data access>` đọc/ghi `<entity/table>`.
6. `<Mapper/Projection>` map sang `<DTO/Response>` bằng `<ProjectTo/Select/Mapper/N/A>` nếu có.
7. `<Integration/Background job/Event>` gọi hoặc phát `<downstream>` nếu có.
8. Hệ thống trả `<response>` hoặc chuyển trạng thái sang `<state>`.

## 5. Sequence Dạng Text

```text
<caller>
  -> <controller/job/consumer>: <method/request/event>
  -> <validator/guard>: validate <rule>
  -> <service/use case>: <method>
  -> <data access>: read/write <entity/table>
  -> <mapper/projection>: <DTO/response mapping hoặc N/A>
  -> <downstream/job/event>: <call/enqueue/publish hoặc N/A>
  -> <service/use case>: update state/result
  -> <caller>: <response/result>
```

## 6. Rule Nghiệp Vụ Và Nơi Enforce

| Rule | Enforced tại | Lỗi/response khi vi phạm | Test/verify |
|---|---|---|---|
| `<rule>` | `<validator/service/entity/db>` | `<error/status>` | `<unit/manual/N/A>` |

## 7. State Transition

| Trạng thái trước | Trigger | Trạng thái sau | Điều kiện | Ghi chú |
|---|---|---|---|---|
| `<state hoặc N/A>` | `<action/event>` | `<state hoặc N/A>` | `<condition>` | `<ghi chú>` |

## 8. Data Read/Write Và Projection

| Store/Table/Entity | Read | Write | Field quan trọng | Mapping/projection | Ghi chú |
|---|---|---|---|---|---|
| `<Entity>` | `<Có/Không>` | `<Có/Không>` | `<field>` | `<ProjectTo/Select/Mapper/N/A>` | `<ghi chú>` |

## 9. Integration, Idempotency, Retry

- **Upstream/downstream:** `<system hoặc N/A>`
- **Endpoint/topic/job:** `<path/topic/job hoặc N/A>`
- **Idempotency key:** `<key hoặc N/A>`
- **Retry behavior:** `<policy hoặc N/A>`
- **Timeout/failure behavior:** `<behavior>`
- **Stub/mock mode:** `<cách fake dependency hoặc N/A>`

## 10. Config Và Dependency

| Config/env/file | Giá trị cần biết | Dùng cho | Bắt buộc khi deploy/test |
|---|---|---|---|
| `<path:key>` | `<value/example>` | `<purpose>` | `<Có/Không>` |

## 11. Test Coverage Và Verify Nhanh

- **Unit test liên quan:** `<path hoặc N/A>`
- **Manual test guide:** `<docs/Test/... hoặc N/A>`
- **Happy path:** `<cách verify>`
- **Negative path:** `<cách verify>`
- **Idempotency/retry path:** `<cách verify hoặc N/A>`
- **Build/test command đã chạy:** `<command hoặc Not run + lý do>`

## 12. Migration / Schema Note

- **Có đổi schema/entity/ORM config không:** `<Có/Không>`
- **Migration file do agent tạo:** `Không`
- **User cần tự chạy migration:** `<command hoặc N/A>`
- **Verify phụ thuộc migration:** `<Có/Không + chi tiết>`

## 13. Open Items Và Giới Hạn

| Hạng mục | Loại | Ảnh hưởng | Cần làm tiếp |
|---|---|---|---|
| `<item hoặc N/A>` | `<Open/Blocked/Out-of-scope/Risk>` | `<impact>` | `<next step>` |

## 14. Checklist Trước Khi Lưu

- [ ] Tên file đúng `docs/new_flows/<project-or-feature>-<flow-name>-new-flow.md`.
- [ ] Flow đọc độc lập được, không cần mở code mới hiểu ý chính.
- [ ] Có nguồn/file liên quan và trạng thái xác minh.
- [ ] Có actor, entrypoint, permission/input/output.
- [ ] Có flow từng bước và sequence text.
- [ ] Có rule nghiệp vụ và nơi enforce.
- [ ] Có state transition hoặc ghi `N/A`.
- [ ] Có data read/write và mapping/projection.
- [ ] Có integration/idempotency/retry hoặc ghi `N/A`.
- [ ] Có config/dependency hoặc ghi `N/A`.
- [ ] Có test coverage/manual verify hoặc ghi rõ `Not run + lý do`.
- [ ] Có migration/schema note nếu liên quan.
- [ ] Có open items hoặc ghi `N/A`.
