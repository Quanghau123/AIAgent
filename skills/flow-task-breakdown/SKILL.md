---
name: flow-task-breakdown
description: "Break approved requirements into independently verifiable implementation phases and tasks."
---
có thứ tự, bám theo cấu trúc layer thực tế của project.

# Skill Breakdown Task

Phân tích requirement file đã hoàn chỉnh và chia implementation thành các phase độc lập,
có thể build/verify riêng, theo đúng cấu trúc layer thực tế của project.

---

## Project Binding Section

> Section này bind convention riêng của từng project.
> Khi áp dụng sang project khác, chỉ thay phần binding này, không sửa core workflow.

| Placeholder                        | Project-specific value                                                            |
| ---------------------------------- | --------------------------------------------------------------------------------- |
| `<RequirementPathPattern>`         | Đường dẫn requirement, ví dụ: `docs/requirements/<artifact-group-slug>-requirement.md`           |
| `<ProjectLayerOrder>`              | Thứ tự layer, ví dụ: Core → Infrastructure → Web                                  |
| `<HasApplicationLayer>`            | Project có Application layer hay không                                            |
| `<UseCasePattern>`                 | Service-based, CQRS, Vertical Slice, Clean Architecture, v.v.                     |
| `<ModuleRoot>`                     | Folder module chính, ví dụ: `src/Infrastructure/Modules/[Name]/`                  |
| `<EntityFolder>`                   | Folder entity, ví dụ: `Entities/`                                                 |
| `<RequestFolder>`                  | Folder request DTO                                                                |
| `<ResponseFolder>`                 | Folder response DTO                                                               |
| `<ServiceFolder>`                  | Folder service                                                                    |
| `<ValidationFolder>`               | Folder validation/domain validation helper                                        |
| `<ControllerRoot>`                 | Folder controller/API endpoint                                                    |
| `<MigrationProject>`               | Project/folder migration nếu có                                                   |
| `<DatabaseProvider>`               | PostgreSQL, SQL Server, MySQL, v.v.                                               |
| `<MappingSkillOrRule>`             | Mapping convention, ví dụ: AutoMapper, Mapster, manual mapping                    |
| `<EfCoreSkillOrRule>`              | EF/schema convention                                                              |
| `<RepositorySkillOrRule>`          | Repository/query convention                                                       |
| `<DependencyInjectionSkillOrRule>` | DI/service convention                                                             |
| `<ApiDesignSkillOrRule>`           | Controller/route/API convention                                                   |
| `<CodingConventionRule>`           | Coding convention file/rule của project                                           |
| `<DomainEventPattern>`             | Domain event pattern nếu có, ví dụ: MediatR, message bus, custom event dispatcher |
| `<DomainEventInterface>`           | Interface/base type cho event nếu có                                              |
| `<BuildCommand>`                   | Command verify build, ví dụ: `dotnet build`                                       |
| `<TestCommand>`                    | Command chạy test nếu có                                                          |

---

## Điều kiện tiên quyết

- Có requirement file hoàn chỉnh tại `<RequirementPathPattern>`.
- Bắt buộc đọc requirement file trước khi tạo phase plan.
- Không tự suy đoán scope nếu requirement chưa nêu rõ; nếu thiếu thông tin, ghi assumption trong plan.
- Plan phải bám theo cấu trúc layer thực tế của project, không áp đặt architecture khác.

---

## Bước 0 — Khóa Goal Alignment (Chống Goal Drift — BẮT BUỘC)

Trước khi quyết định module boundary hay chia phase:
1. Đối chiếu trực tiếp **`Goal`** và **`Done means`** trong requirement với **prompt gốc của user**.
2. Kiểm tra ngữ cảnh phiên chat hiện tại: nếu chat cũ đang xử lý một tính năng/chủ đề/slug khác hoặc các task sắp chia có dấu hiệu lệch khỏi mục tiêu gốc (**Goal Drift**) → **DỪNG LẠI NGAY**, chỉ rõ điểm lệch và **đề xuất tách phiên chat mới / worktree mới** thay vì trộn task ngoài phạm vi vào plan.
3. Mọi phase được chia ở các bước sau phải phục vụ trực tiếp `Goal` và `Done means` đã chốt.

---

## Module Boundary Decision

Trước khi chia phase, xác định requirement thuộc **một aggregate/module** hay **nhiều aggregate/module độc lập**.

### Decision Rule

Đếm top-level resource được expose như API endpoint hoặc use-case entrypoint độc lập.

| Condition                                                | Decision                       |
| -------------------------------------------------------- | ------------------------------ |
| 1 resource → 1 controller/endpoint group                 | Single module                  |
| 2+ independent resources → 2+ controller/endpoint groups | Separate modules               |
| Child entity không có endpoint riêng                     | Nằm trong parent module        |
| Join table/value object không có lifecycle/API riêng     | Nằm trong aggregate/module cha |

### Separate Modules

Nếu requirement có nhiều resource độc lập, mỗi resource có một vertical slice riêng:

<ModuleRoot>/<ResourceA>/
<EntityFolder>/
<RequestFolder>/
<ResponseFolder>/
<ServiceFolder>/
<ValidationFolder>/

<ModuleRoot>/<ResourceB>/
<EntityFolder>/
<RequestFolder>/
<ResponseFolder>/
<ServiceFolder>/
<ValidationFolder>/

<ControllerRoot>/<ResourceA>/<ResourceA>Controller.cs
<ControllerRoot>/<ResourceB>/<ResourceB>Controller.cs

Không gom hai independent resource vào một service kiểu:

I<ResourceA>And<ResourceB>Service

Nếu mỗi resource có controller/API riêng, mặc định mỗi resource có service/use-case boundary riêng.

### Child Entity Không Phải Module Riêng

Child entity, join entity, hoặc value object không có endpoint riêng thì nằm trong module cha.

Ví dụ generic:

Parent resource has endpoint:

- /parent-resources

Child join entity has no endpoint:

- ParentResourceChildLink

=> Child link stays inside ParentResource module.

---

## Phase Quality Criteria

Một phase tốt phải thỏa cả 3 tiêu chí:

1. **Independent** — sau phase này project có thể build/verify riêng.
2. **Small** — tối đa 3–5 file changes, không tính test files.
3. **Verifiable** — có cách kiểm tra rõ ràng: build, test, hoặc manual verification.

---

## Correct Phase Order

Thứ tự phase phải theo `<ProjectLayerOrder>` của project.

Ví dụ project không có Application layer và dùng service-based architecture:

Core / Domain model
→ Infrastructure
→ Web / API

Ví dụ project có Application layer/CQRS:

Domain
→ Application
→ Infrastructure
→ Web / API

Không đảo chiều dependency. Không tạo phase Web/API trước khi contract/service/schema cần thiết chưa có.

---

## Default Phase Template for Service-Based CRUD Project

> Template này dùng cho project service-based CRUD.
> Nếu project dùng CQRS/Vertical Slice/Clean Architecture, thay phase theo `<UseCasePattern>` trong Project Binding Section.

---

### Phase 1 — Entity & Persistence Configuration

Files thường chạm:

<ModuleRoot>/<Resource>/<EntityFolder>/<Entity>.cs
<MigrationProject>/

Goal:

- Tạo hoặc chỉnh entity.
- Cấu hình table/column/index/relationship.
- Chuẩn bị migration nếu user đã xác nhận schema change.

Rules:

- Follow `<EfCoreSkillOrRule>`.
- Không tự thay đổi schema nếu user chưa xác nhận.
- Không tự chạy migration.
- Nếu phase chỉ là planning, ghi rõ migration cần tạo nhưng không execute.

---

### Phase 2 — Repository / Domain Validation Helpers

Files thường chạm:

<ModuleRoot>/<Resource>/<ValidationFolder>/<Resource>Validation.cs

Goal:

- Tạo helper kiểm tra uniqueness, existence, availability, domain condition.
- Tách domain query/validation reusable khỏi service chính.

Skip phase này nếu không có uniqueness/existence/domain validation cần tái sử dụng.

Rules:

- Follow `<RepositorySkillOrRule>`.
- Không tạo custom repository subclass nếu project dùng extension method convention.
- Không load thừa entity nếu chỉ cần existence check.

---

### Phase 3 — Requests, Responses & Mapping

Files thường chạm:

<ModuleRoot>/<Resource>/<RequestFolder>/<Action><Resource>Request.cs
<ModuleRoot>/<Resource>/<ResponseFolder>/<Resource>Response.cs
<ModuleRoot>/<Resource>/<MappingFolder>/<Resource>Mapping.cs

Goal:

- Tạo request DTO.
- Tạo response DTO.
- Tạo mapping/projection config theo mapping library của project; nếu dùng AutoMapper cho query/list, dùng `ProjectTo<TResponse>` theo convention.

Rules:

- Follow `<MappingSkillOrRule>`.
- Follow `<CodingConventionRule>` nếu project có rule về DTO, validator, message, naming.
- Không hard-code mapping library như AutoMapper nếu project binding không dùng AutoMapper.

---

### Phase 4 — Service / Use Case Implementation

Files thường chạm:

<ModuleRoot>/<Resource>/<ServiceFolder>/<Resource>Service.cs

Goal:

- Tạo interface và implementation cho business logic.
- Implement create/search/get/update/delete hoặc use-case tương ứng.
- Áp dụng DB access pattern, transaction, validation, mapping.

Rules:

- Follow `<DependencyInjectionSkillOrRule>`.
- Follow `<RepositorySkillOrRule>`.
- Follow `<ApiDesignSkillOrRule>` nếu service method name phải match controller method name.
- Forward `CancellationToken`.
- Không inject DB context trực tiếp nếu project dùng code-repository/unit-of-work.

---

### Phase 5 — Controller / API Endpoint

Files thường chạm:

<ControllerRoot>/<Resource>/<Resource>Controller.cs

Goal:

- Expose API endpoint hoặc route group.
- Bind request/response.
- Gọi service/use-case đúng method.
- Áp dụng route, status code, auth, versioning theo convention.

Rules:

- Follow `<ApiDesignSkillOrRule>`.
- Controller không chứa business logic.
- Controller không truy cập repository/database trực tiếp.

---

### Phase 6 — Domain Events / Cross-Module Side Effects

Files thường chạm:

<ModuleRoot>/<SourceModule>/<EventFolder>/<EventName>.cs
<ModuleRoot>/<TargetModule>/<HandlerFolder>/<EventName>Handler.cs

Goal:

- Tạo event và handler cho side effect cross-module.
- Tách side effect khỏi service chính nếu operation ảnh hưởng module khác.

Chỉ thêm phase này nếu requirement có cross-module side effect rõ ràng.

Rules:

- Follow `<DomainEventPattern>`.
- Event dùng `<DomainEventInterface>` nếu project có.
- Không tạo domain event cho logic nội bộ đơn giản trong cùng module nếu service xử lý trực tiếp là đủ.

---

## Phase Template for CQRS / Application Layer Project

Nếu `<UseCasePattern>` là CQRS hoặc project có Application layer, dùng phase order tương ứng:

### Phase 1 — Domain Model & Persistence

<DomainRoot>/<Resource>/
<InfrastructureRoot>/Persistence/Configurations/
<MigrationProject>/

### Phase 2 — Application Contracts

<ApplicationRoot>/<Resource>/Requests/
<ApplicationRoot>/<Resource>/Responses/
<ApplicationRoot>/<Resource>/Mappings/
<ApplicationRoot>/<Resource>/Validators/

### Phase 3 — Commands / Queries / Handlers

<ApplicationRoot>/<Resource>/Commands/
<ApplicationRoot>/<Resource>/Queries/
<ApplicationRoot>/<Resource>/Handlers/

### Phase 4 — Infrastructure Integrations

<InfrastructureRoot>/Services/
<InfrastructureRoot>/Repositories/

### Phase 5 — API Endpoint

<WebRoot>/Controllers/

Chỉ dùng template này nếu Project Binding Section xác nhận project có Application layer hoặc CQRS.

---

## Pre-Commit Checklist per Phase

Trước khi finalize từng phase, verify:

- [ ] Phase có thể build độc lập bằng `<BuildCommand>`?
- [ ] Có file nào thuộc phase khác bị sửa không?
- [ ] Có dependency bị đảo chiều không?
- [ ] Có hơn 5 file changes không? Nếu có, split thêm.
- [ ] Có schema change chưa được user xác nhận không?
- [ ] Có route/API mới nhưng thiếu service/use-case không?
- [ ] Có service/use-case truy cập DB sai convention không?
- [ ] Có async DB call thiếu `CancellationToken` không?

---

## Signs a Phase Is Too Large

Một phase quá lớn nếu có một trong các dấu hiệu:

- Hơn 5 file changes.
- Phase description dùng quá nhiều “and”.
- Không thể mô tả goal trong một câu rõ ràng.
- Vừa thay schema, vừa implement service, vừa expose API trong cùng phase.
- Vừa thêm module A, vừa thêm module B độc lập trong cùng phase.
- Không thể verify riêng sau phase đó.

---

## Complexity Labels

Gán một label cho mỗi phase để user review scope dễ hơn.

| Label       | Khi dùng                                                                                   |
| ----------- | ------------------------------------------------------------------------------------------ |
| **Simple**  | Thêm field, thêm property, chỉnh validation nhỏ, thêm endpoint wrapper đơn giản            |
| **Medium**  | Thêm entity, thêm service method, thêm request/response/mapping                            |
| **Complex** | Thêm module mới, nhiều aggregate, cross-module event, external integration, background job |
| **Risky**   | Schema migration lớn, data migration, breaking API change, auth/permission change          |

---

## Output Format

Với mỗi phase, dùng format:

### Phase N — [Short name] ([Simple/Medium/Complex/Risky])

**Goal:** [One sentence describing what this phase achieves]

**Files:**

- `path/to/file.cs` — [what changes]

**Verify by:** [How to confirm this phase is correct — build check, unit test, manual step]

Nếu có assumption, thêm trước danh sách phase:

## Assumptions

- [Assumption 1]
- [Assumption 2]

Nếu phát hiện nhiều module độc lập, thêm module decision:

## Module Decision

Requirement exposes [N] independent resources:

- `<ResourceA>` → separate module
- `<ResourceB>` → separate module

Decision: split into separate vertical slices.

---

## Output Example

## Module Decision

Requirement exposes 1 resource:

- `<Resource>` → single module

Decision: use `<ModuleRoot>/<Resource>/`.

### Phase 1 — Entity & Persistence Configuration (Medium)

**Goal:** Add persistence model and database configuration for `<Resource>`.

**Files:**

- `<ModuleRoot>/<Resource>/<EntityFolder>/<Resource>.cs` — add entity and configuration
- `<MigrationProject>/` — add migration only after schema confirmation

**Verify by:** Run `<BuildCommand>` and confirm entity configuration compiles.

### Phase 2 — Requests, Responses & Mapping (Medium)

**Goal:** Add API contract and mapping for `<Resource>`.

**Files:**

- `<ModuleRoot>/<Resource>/<RequestFolder>/Create<Resource>Request.cs` — add create request and validator
- `<ModuleRoot>/<Resource>/<RequestFolder>/Search<Resource>Request.cs` — add search request
- `<ModuleRoot>/<Resource>/<ResponseFolder>/<Resource>Response.cs` — add response DTO and mapping

**Verify by:** Run `<BuildCommand>` and confirm mapping configuration compiles.

---

## Things to Avoid

| Rule                                                                                         | Why                                            |
| -------------------------------------------------------------------------------------------- | ---------------------------------------------- |
| Hard-code path như `src/Infrastructure/Modules/[Name]/` nếu guideline dùng cho nhiều project | Mỗi project có cấu trúc module khác nhau       |
| Hard-code `Migrators.PostgreSql`                                                             | Provider/migration project có thể khác         |
| Hard-code AutoMapper, `Messages<T>`, FluentValidation, MediatR                               | Project có thể dùng convention khác            |
| Chia phase theo controller trước entity/service                                              | Dễ đảo dependency                              |
| Gom nhiều independent resources vào một service                                              | Mỗi API resource độc lập nên có boundary riêng |
| Tạo phase quá lớn với entity + service + controller + migration cùng lúc                     | Khó review và khó verify                       |
| Bỏ qua bước đọc requirement                                                                  | Plan dễ sai scope                              |
| Tạo domain event khi không có cross-module side effect                                       | Làm flow phức tạp không cần thiết              |
| Đưa child entity/join entity không có endpoint thành module riêng                            | Làm module boundary sai                        |
| Quên verify mỗi phase                                                                        | Phase không còn độc lập                        |


## Khi Nào Bắt Buộc Chia Nhỏ

Không gom thành một phase lớn nếu task có nhiều phần có thể verify độc lập. Bắt buộc cân nhắc chia nhỏ khi có:

- Nhiều business rule hoặc logic tính toán có nhánh riêng.
- Query/filter/sort/pagination/projection phức tạp.
- Mapping DTO/response và `ProjectTo` cần verify riêng theo convention.
- Validation/permission/state transition độc lập.
- Schema/entity/config thay đổi kèm service/API.
- Background job/cache/event/integration side effect.
- Nhiều module/bounded context.

Mỗi phase nhỏ phải có `Goal`, `Files`, `Verify by` riêng. Không chuyển phase tiếp theo nếu phase hiện tại chưa build/test focused hoặc chưa ghi blocker.

---

## Done when:
- Đã qua **Bước 0 — Goal Alignment**: mọi phase bám sát `Goal` & `Done means` theo prompt gốc của user, không bị Goal Drift từ ngữ cảnh chat cũ.
- Kế hoạch phân rã task thỏa mãn cả 3 tiêu chí: Độc lập (Independent), Nhỏ gọn (Small <= 5 files), và Có thể kiểm chứng (Verifiable).
- Thứ tự các phase tuân thủ đúng chiều phụ thuộc kiến trúc (Database/Persistence -> Domain/Service -> Contracts -> Web/API -> Side effects).

## Next step:
- Chuyển sang `flow-plan-output` để định dạng và ghi kế hoạch ra file `docs/plans/<artifact-group-slug>-plan.md`.
