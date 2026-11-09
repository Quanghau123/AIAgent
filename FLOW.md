# FLOW.md - Request Routing And Lifecycle

File này là router chính cho Codex. Mục tiêu là chọn đúng context cần đọc, tránh trùng lặp và tránh tốn token. Sau khi route xong, chỉ load file/skill/artifact liên quan.

## Nguyên Tắc Routing

- Luôn bắt đầu từ `AGENTS.md`, sau đó đọc file này.
- Đọc `CODEX.md` khi request liên quan code, kiến trúc, command, testing, migration hoặc delivery.
- Đọc `rules/skills-routing.md` trước khi chọn public skill.
- Đọc `WORKFLOW.md` chỉ khi request là implement, test, verify, delivery report hoặc phase handoff.
- Không đọc cả thư mục; tìm file bằng TASK-ID, module name, feature slug, endpoint, class hoặc artifact name.
- Mọi artifact cùng một chức năng phải dùng chung `artifact-group-slug`; xem `docs/ARTIFACT_NAMING.md`.
- Với task code không-trivial: discovery -> requirement/impact -> design/reuse -> implement -> verify -> self review.
- Discovery code bắt buộc phải tìm pattern/reuse trước khi tạo mới: base class/service/repository/helper/extension, AutoMapper/Profile/ProjectTo, generic filter/paging/search, response wrapper/error convention, permission service, RedisStream/ES/cache/job/integration component nếu task chạm các phần này.
- Nếu tìm thấy pattern có sẵn nhưng chưa chắc cách dùng, dừng và đọc 1-2 file mẫu cùng convention hoặc hỏi user; không tự code song song pattern mới.

## Phân Loại Request

Khi user gửi yêu cầu, phân loại bằng dấu hiệu:

- **Simple fix / Bug nhỏ:** fix nhanh, scope rõ, không đổi behavior/luồng/schema. Không cần BA/brainstorm/plan. Load CODEX.md + skill kỹ thuật trước khi viết code.
  **Guard:** Nếu trong khi implement phát hiện thay đổi behavior/luồng/schema hoặc scope mở rộng, dừng lại, re-classify thành Non-trivial hoặc hỏi user. Không tiếp tục implement theo hướng simple fix.
- **Non-trivial:** có rule phức tạp, đổi behavior/schema, nhiều module, cần permission/cache/job/background/migration. Cần BA (nếu có business context) → brainstorm → requirement → plan → user confirm plan trước implement.
- **Không chắc:** hỏi user: "Đây là simple fix hay non-trivial feature? Nếu non-trivial mình cần BA/brainstorm/requirement/plan trước."

## Route Theo Request

| Request | Dấu hiệu | Đọc thêm | Output chính |
|---|---|---|---|
| BA import/split | User cung cấp tài liệu BA lớn gồm nhiều module/CRUD/rule | `docs/ba/README.md`, `docs/ba/template-ba-module.md`, `docs/ba/template-ba-split-index.md`, skill `ops-solution-design` | Nhiều BA docs nhỏ + split index |
| Project discovery | User muốn hiểu project, rule, convention, architecture; chưa yêu cầu code | skill `ops-project-discovery` | Tóm tắt rule/convention/context liên quan |
| Requirement/BA | Feature mới, yêu cầu mơ hồ, cần làm rõ nghiệp vụ | `agents/ba-analyst.md`, skills `flow-requirements-elicitation`, `flow-requirements-output` | `docs/requirements/*` |
| Plan | Đã có requirement, cần chia phase/task | `agents/plan-agent.md`, skills `flow-task-breakdown`, `flow-plan-output` | `docs/plans/*` |
| Design | Cần chọn kiến trúc, pattern, transaction, integration, cache, background, storage | skill `ops-solution-design` | Design decision + trade-off + impact |
| Implement | User yêu cầu sửa code hoặc làm một TASK-ID | `CODEX.md`, `WORKFLOW.md`, `agents/implement-agent.md`, skill kỹ thuật liên quan | Code, unit test, docs delivery liên quan |
| Code review | User yêu cầu review hoặc sau khi implement cần tự kiểm tra sâu | skill `ops-code-review-checklist` | Findings/checklist + fix đề xuất |
| API/controller | Chạm endpoint, route, request binding, response wrapper, permission, success/error message | skills `code-api-design`, `ops-message-convention` | Controller/API đúng convention |
| Entity/schema/query | Chạm entity, ORM config, DbContext/session, relationship, query DB | skills `code-ef-core`, `code-repository` nếu phù hợp stack | Code schema/query + migration note nếu schema đổi |
| Module/folder | Tạo/tách module, di chuyển file, chọn bounded context | skill `code-module-structure` | Cấu trúc module đúng layer |
| Service/DB access | Viết service có repository/transaction/query/filter/exception/business error | skills `code-repository`, `code-dependency-injection`; thêm `code-validations`, `ops-message-convention` nếu có rule input/business/error | Service đúng pattern |
| Unit test | Logic nghiệp vụ, validation, idempotency, state transition, query/filter/message | skills `code-unit-test`; thêm `ops-message-convention` nếu test message/error contract | Unit test focused |
| Build recovery | Build/test lỗi lock output, build server, compiler server, generated files | skill `infra-dotnet-build-recovery` nếu là .NET | Cleanup/verify theo quy trình |
| Old flow | Trace flow cũ, debug call chain, compare/migrate/backward compatibility | `agents/old-flow-analyst.md`, skill `flow-old-flow-analysis` | `docs/old_flows/*` hoặc phân tích trực tiếp |
| New flow | Behavior hoặc end-to-end flow thay đổi sau implement | skill `flow-new-flow-output` | `docs/new_flows/*` |
| Test guide | Cần manual verification, seed/mock/stub, evidence | skill `flow-test-guide-output` | `docs/Test/*` |
| Delivery report | Kết thúc task/phase hoặc cần status | skill `flow-delivery-report` | `docs/report/*` |
| Risk | User yêu cầu ghi nhận risk/open decision | skill `flow-risk` | `docs/risks/*` |
| Humanize | Rewrite text bớt AI/robotic/tự nhiên hơn | skill `flow-humanizer` | Text đã rewrite |
| Prompt Guide | User hỏi cách viết prompt hoặc request quá mơ hồ | `docs/PROMPT_GUIDE.md` | Prompt mẫu đúng mục đích |
| Simple fix / Bug nhỏ | Fix nhỏ, scope rõ, không thay đổi behavior, luồng hoặc schema | Không cần BA/brainstorm/plan. Load CODEX.md + skill kỹ thuật + code → fix → verify → update report | Code, unit test nếu có, delivery report |
| Non-trivial feature | Thay đổi behavior, schema, rule phức tạp, nhiều module, cần permission/cache/job/background/migration | BA (nếu có business) → brainstorm → requirement → plan → user confirm plan → implement → new_flow → Test → report | Code, unit test, delivery report |
| Update existing feature / Continuation | Sửa tính năng đã có, thay đổi behavior/phạm vi, hoặc tiếp tục phase cũ | `agents/orchestrator-agent.md` → continuation workflow | Requirement (nếu chưa có) → plan (nếu cần) → implement → new_flow → Test → report |
## Context Loading Theo Scope

### Nếu Có TASK-ID

1. Nếu tồn tại, tìm TASK-ID trong `docs/04-backend-task-breakdown.md`.
2. Xác định `artifact-group-slug`, ví dụ `media-owner-create` hoặc `media-owner-create-uc26`; nếu nhiều BA source trùng domain/action thì ưu tiên slug có UC/TASK/phase/source rõ ràng. Sau đó tìm file cùng prefix trong `docs/ba` trước khi đọc requirement/plan nếu task cần nghiệp vụ.
3. Tìm artifact cùng `artifact-group-slug` hoặc TASK-ID trong `docs/brainstorms`, `docs/requirements`, `docs/risks`, `docs/old_flows`, `docs/plans`, `docs/Test`, `docs/new_flows`, `docs/report`.
4. Nếu tìm nhiều artifact gần giống nhau, mở split index hoặc hỏi user chọn đúng `artifact-group-slug`; không đọc tràn lan.
5. Chỉ đọc `docs/old_flows` nếu TASK-ID hoặc user yêu cầu old-flow/compatibility/debug.
### Nếu Có Module/Endpoint/Class

1. Tìm code hiện có bằng module name, endpoint, controller, service, entity hoặc request/response class.
2. Đọc pattern tương tự trong module gần nhất trước khi tạo file mới.
3. Chỉ đọc skill kỹ thuật ứng với file đang chạm.

### Nếu Request Chỉ Là Hỏi/Review

1. Đọc đúng file liên quan đến câu hỏi.
2. Không tự chuyển sang implement nếu user chưa yêu cầu sửa.
3. Nếu phát hiện thiếu context, nêu rõ giả định hoặc hỏi lại ngắn gọn.

## Lifecycle Chuẩn

```text
Nhận request
  -> route bằng FLOW.md
  -> xác định TASK-ID / module / feature slug / endpoint / artifact
  -> đọc source of truth liên quan, ưu tiên BA doc nhỏ đúng chức năng trong docs/ba nếu có nghiệp vụ
  -> nạp rule/convention/architecture theo scope
  -> tạo/cập nhật brainstorm, requirement, flow-risk và plan trước khi code nếu task không-trivial
  -> tìm code/pattern có sẵn để reuse/extend trước khi tạo mới
  -> ghi rõ trong plan/implementation note: file/class nào reuse, kế thừa, extend hoặc lý do phải tạo mới
  -> kiểm tra mapping/query/filter: nếu project dùng AutoMapper/ProjectTo/generic filter thì phải theo convention đó, không manual mapping/filter riêng
  -> chọn design và chia task/phase nhỏ nếu task có nhiều rule/logic/query/API/side effect
  -> đọc skill đúng kỹ thuật hoặc output artifact
  -> user xác nhận plan nếu cần
  -> nếu user clarify/đổi quyết định sau khi đã có artifact, đồng bộ lại requirement/plan/test/report cùng slug trước khi code tiếp
  -> thực hiện task trong scope nhỏ nhất
  -> verify focused nếu có thể
  -> self review quality/performance/security
  -> kiểm tra artifact consistency và stale decision trước report cuối
  -> cập nhật docs/Test, docs/new_flows và docs/report
  -> báo cáo trạng thái, blocker và file đã đổi
```

## Artifact Consistency Gate

Khi user đổi quyết định, clarify contract, bỏ/thêm field, đổi route, đổi filter/search hoặc đổi acceptance criteria sau khi đã tạo requirement/plan:

- Dừng implement đang làm nếu thay đổi ảnh hưởng behavior/API/query/test.
- Cập nhật tất cả artifact cùng `artifact-group-slug`: requirement, plan, flow-risk/open decision, test guide, new flow và report nếu có.
- Tìm stale decision bằng keyword cũ và mới trong artifact cùng slug; ví dụ field/route/flag đã bị loại bỏ không được còn trong scope/AC/phase/test expected.
- Nếu requirement và plan mâu thuẫn, requirement/user clarification mới nhất thắng; plan phải được cập nhật trước khi code tiếp.
- Ghi rõ trong report phần nào đã đổi do clarification và artifact nào đã sync.
- Không báo `Done` nếu còn stale requirement/plan/test expectation trái với quyết định mới nhất.
## Artifact Rules

| Artifact | Khi nào cập nhật | Skill |
|---|---|---|
| `docs/ba/README.md` | Index/hướng dẫn đọc BA docs theo module/feature | `ops-project-discovery` hoặc `ops-solution-design` |
| `docs/ba/template-ba-module.md` | Template bắt buộc cho BA module/feature/action docs | `flow-requirements-elicitation` hoặc BA import/split |
| `docs/ba/template-ba-split-index.md` | Template bản đồ tách BA source lớn thành file nhỏ | BA import/split |
| `docs/ba/*` | Nguồn nghiệp vụ do BA cung cấp | `ops-project-discovery` hoặc `ops-solution-design` |
| `docs/brainstorms/template-brainstorm.md` | Template bắt buộc cho brainstorm | `ops-solution-design` |
| `docs/brainstorms/*` | Phân tích trước plan/implement task không-trivial | `ops-project-discovery` + `ops-solution-design` |
| `docs/requirements/*` | Requirement mới hoặc thay đổi nghiệp vụ đã được chốt | `flow-requirements-output` |
| `docs/plans/*` | Chia phase/task từ requirement | `flow-plan-output` |
| `docs/old_flows/*` | Trace/debug/migrate flow cũ | `flow-old-flow-analysis` |
| `docs/new_flows/template-new-flow.md` | Template bắt buộc cho new flow | `flow-new-flow-output` |
| `docs/new_flows/*` | Behavior/end-to-end flow thay đổi | `flow-new-flow-output` |
| `docs/Test/template-test-guide.md` | Template bắt buộc cho test guide/evidence | `flow-test-guide-output` |
| `docs/Test/*` | Có implementation cần manual verify, seed/mock/stub hoặc migration note | `flow-test-guide-output` |
| `docs/report/template-delivery-report.md` | Template bắt buộc cho delivery report | `flow-delivery-report` |
| `docs/report/*` | Kết thúc task/phase hoặc cần delivery status | `flow-delivery-report` |
| `docs/risks/*` | Có risk/open decision cần theo dõi | `flow-risk` |
## Done Check

Trước khi kết thúc một delivery task, kiểm tra:

- Scope đã khớp request/TASK-ID.
- Rule/convention/architecture liên quan đã được nạp và áp dụng.
- Requirement, impact, risk và backward compatibility đã được xem xét.
- Design bám pattern hiện có hoặc đã nêu lý do/trade-off nếu chọn khác.
- Task lớn đã được chia phase nhỏ khi có nhiều rule, logic tính toán, query, API contract hoặc side effect.
- Code thay đổi đúng module/layer và không kéo refactor ngoài scope.
- Unit test focused đã thêm/cập nhật nếu có logic nghiệp vụ mới và repo có test pattern.
- Verify focused đã chạy hoặc blocker môi trường được ghi rõ.
- Self review đã kiểm tra quality, database, mapping/projection, performance, security, infra-logging và hardcode/secret.
- Artifact consistency đã kiểm tra: requirement/plan/test/report cùng slug không còn stale route/field/decision cũ sau user clarification.
- `docs/new_flows`, `docs/Test`, `docs/report` đã cập nhật nếu behavior thay đổi.
- Migration note đã ghi nếu schema/entity/ORM configuration đổi.
- Nếu `git status` lỗi `dubious ownership`/`safe.directory`, report phải ghi lỗi chính và hướng xử lý, không bỏ trống trạng thái Git.
- Final response nêu file chính đã đổi, verify result và việc user cần làm tiếp nếu có.
