# WORKFLOW - Delivery

File này mô tả quy trình delivery chung cho task implement/test/verify/report. Routing request nằm ở `FLOW.md`; danh sách skill nằm ở `agent/shared/rules/skills-routing.md`.

## Mục Tiêu

- Làm theo một TASK-ID, phase hoặc scope rõ ràng; không gom nhiều scope mơ hồ.
- Không code khi chưa hiểu rule, requirement, impact và convention liên quan.
- Luôn đọc context nghiệp vụ/plan/risk liên quan trước khi code.
- Sửa code theo module/layer hiện có, không refactor ngoài scope.
- Kết thúc task bằng verify focused, self review, artifact delivery và report trạng thái.

## Input Theo Scope

Chỉ đọc file liên quan, tìm bằng TASK-ID, module name, feature slug, endpoint hoặc `artifact-group-slug`. Mọi artifact cùng chức năng phải dùng chung prefix này; xem `docs/ARTIFACT_NAMING.md`.

- Task source: `docs/04-backend-task-breakdown.md` nếu có TASK-ID và file này tồn tại.
- BA/business source: `docs/ba/README.md`, `docs/ba/template-ba-module.md`, `docs/ba/template-ba-split-index.md`, and related `docs/ba/*` files.
- Requirement/BRD: `docs/requirements/*`.
- Plan/context: `docs/plans/*`.
- Risk/open decision: `docs/risks/*`.
- Test/report trước đó: `docs/Test/*`, `docs/report/*`.
- Old flow: `docs/old_flows/*` chỉ khi cần trace, compare, migrate, debug hoặc backward compatibility.
  Không dùng `docs/new_flows/*` làm source duy nhất để suy ngược requirement; đây chủ yếu là output sau implement.

## Pipeline Chuẩn

### Import BA Source Lớn

```text
Nhận BA source lớn
  -> đọc toàn bộ để hiểu scope
  -> tách theo module/domain/feature/action nhỏ
  -> chọn artifact-group-slug cho từng phần, thêm UC/TASK/phase/source ở cuối nếu trùng
  -> tạo BA docs nhỏ trong docs/ba/<module>/<artifact-group-slug>-ba.md
  -> tạo docs/ba/<source-slug>-split-index.md
  -> hỏi user/BA nếu có open question hoặc split chưa chắc
```

### Delivery Một Chức Năng

```text
Chọn 1 chức năng/TASK-ID/phase rõ ràng
  -> xác định artifact-group-slug và đọc BA doc nhỏ đúng chức năng trong docs/ba
  -> đọc split index/overview BA liên quan nếu có
  -> kiểm tra old_flows nếu sửa/migrate/debug behavior cũ
  -> tạo/cập nhật brainstorm trong docs/brainstorms
  -> tạo/cập nhật requirements trong docs/requirements
  -> ghi risks/open decisions trong docs/risks nếu có
  -> tạo/cập nhật plan trong docs/plans
  -> user review/xác nhận plan trước khi code nếu task không-trivial
  -> nếu user clarify sau đó, sync requirement/plan/test/report cùng slug trước khi implement tiếp
  -> đọc skill kỹ thuật bắt buộc theo FLOW.md
  -> implement theo từng task/phase nhỏ
  -> thêm/cập nhật unit test nếu có business logic mới
  -> chạy verify focused hoặc ghi blocker môi trường
  -> cập nhật test guide/evidence trong docs/Test
  -> cập nhật new flow trong docs/new_flows
  -> cập nhật delivery report trong docs/report
  -> chỉ commit/push khi user yêu cầu
```

Không bỏ qua BA docs nếu chức năng có nghiệp vụ. Nếu BA docs chưa có hoặc không đủ rõ, ghi blocker/open question thay vì tự suy luận.

## Requirement/Plan Change Control

Khi acceptance criteria, API contract, response field, filter/search behavior hoặc route thay đổi trong lúc làm:

- Treat như một requirement revision, không phải ghi chú chat rời rạc.
- Cập nhật requirement trước, sau đó cập nhật plan/test guide/report cùng `artifact-group-slug`.
- Xóa hoặc đánh dấu rõ decision cũ đã bị thay thế; không để field/route/boolean/AC cũ còn trong checklist hoặc expected response.
- Chạy keyword self-check trên artifact cùng slug với cả thuật ngữ cũ và mới trước khi code tiếp.
- Nếu plan đã approved nhưng requirement đổi, plan trở lại trạng thái `Updated theo requirement finalized` và cần user confirm lại nếu scope/behavior thay đổi đáng kể.
## Task Breakdown

Không gom một yêu cầu lớn thành một lần sửa duy nhất nếu bên trong có nhiều rule, logic tính toán, query, API contract, state transition hoặc side effect. Chia nhỏ khi việc chia nhỏ giúp giảm rủi ro, dễ review, dễ rollback, dễ test hoặc dễ fix lỗi. Không chia máy móc với chức năng đơn giản.

Nên chia task/phase khi có một trong các dấu hiệu:

- Có nhiều business rule hoặc rule có nhánh tính toán riêng.
- Vừa thay data/model/schema vừa thay service/query/API.
- Có validation, mapping, permission, logging/cache/background job độc lập cần verify riêng.
- Có nhiều module/bounded context hoặc nhiều integration boundary.
- Một thay đổi cần unit test riêng trước khi nối vào API/runtime flow.
- User/reviewer khó review nếu tất cả nằm trong một patch lớn.

Mỗi task/phase nhỏ nên có mục tiêu rõ, file/area dự kiến, verify riêng và tiêu chí Done riêng. Sau mỗi phase quan trọng phải build/test focused hoặc ghi blocker trước khi chuyển phase tiếp theo.

Ví dụ thứ tự thường gặp: schema/data -> entity/model -> request/DTO -> validation -> mapping/ProjectTo -> repository/query -> service/business logic -> API -> permission -> logging/cache/background job -> docs/test/report.

## Quy Tắc Reuse

Trước khi tạo mới, kiểm tra module/service/base service/repository/generic repository/dynamic CRUD/shared component/base controller/base validator/DTO/base response/extension method/mapper profile/middleware/filter/pipeline behavior/infrastructure tương tự.

Ưu tiên: kế thừa pattern phù hợp -> reuse -> extend -> cuối cùng mới tạo mới.

## Quy Tắc Module

Khi thêm feature mới, mặc định đi theo bounded context/module riêng nếu feature có entity, service hoặc API riêng.

```text
src/
  Core/
  Infrastructure/
    Facades/
    Modules/
      <ModuleName>/
        Entities/
        Requests/
        Responses/
        Services/
        Validations/
        Mappings/
        Settings/
        BackgroundJobs/
        Seeders/
  Web/
    Controllers/
      <ModuleName>/
        <Resources>Controller.cs
```

Không gom service/request/response của nhiều bounded context vào thư mục tổng kiểu `CommonFeature`, `Integration`, `Common`, `Sync` nếu chúng có lifecycle riêng. Nếu cần shared code, ưu tiên facades/helper/shared abstraction hiện có.

## Definition Of Done

Một delivery task/phase chỉ được coi là xong khi có đủ:

- Code đúng requirement, đúng scope, đúng module/layer, không kéo refactor ngoài task.
- Rule/convention/architecture liên quan đã được áp dụng hoặc conflict đã được nêu rõ.
- Unit test focused cho business rule, service policy, validation, idempotency hoặc state transition mới nếu repo có test pattern.
- Verify focused đã chạy, hoặc blocker môi trường được ghi rõ kèm command/lỗi chính.
- Self review đã kiểm tra duplicate/dead code/warning/bug hiển nhiên/query dư/async/cancellation/hardcode/exception và mapping/projection đúng convention.
- Artifact consistency đã kiểm tra sau clarification: requirement, plan, test guide và report không mâu thuẫn nhau.
- Performance/security impact đã kiểm tra với thay đổi runtime hoặc public API.
- `docs/new_flows/*` cập nhật nếu behavior/end-to-end flow thay đổi.
- `docs/Test/*` cập nhật manual verification, seed/mock/stub, expected result và migration note nếu cần.
- `docs/report/*` cập nhật việc đã làm/chưa làm, build/test result, blocker và tóm tắt thay đổi.

Không chuyển sang phase tiếp theo nếu trạng thái test/report của phase hiện tại chưa rõ.

## Build Và Test

- Chạy test/build nhỏ nhất liên quan trước, rồi mới mở rộng nếu cần.
- Nếu lệnh build/test .NET lỗi do lock thư mục build output, `MSBuild`, `VBCSCompiler`, file read-only hoặc generated files, dùng skill `dotnet-build-recovery`.
- Không lặp lại nhiều lệnh build ngẫu nhiên khi chưa xử lý lock/build server.
- Nếu không verify được, ghi nguyên nhân vào `docs/report/*` với command đã chạy và lỗi chính.
- Trên Windows/PowerShell, ưu tiên patch nhỏ bằng tool patch chuẩn; nếu shell encoding/newline làm hỏng patch, dùng edit script exact-match, kiểm tra diff ngay sau đó và ghi lại trong report nếu có rủi ro.
- Khi chèn action vào controller, dùng marker cấu trúc an toàn (class/action boundary) và build/self-review XML doc để tránh đặt action vào giữa comment hoặc attribute.

## Migration

- Agent không tự tạo migration file và không tự chạy migration command.
- Khi task đổi entity/schema/ORM configuration, chỉ sửa code liên quan và ghi migration note trong `docs/Test/*` + `docs/report/*`:
  - schema/entity/config nào đã đổi
  - migrator/project/tool nào liên quan
  - lệnh migration user cần tự chạy để sinh migration file
  - phần verify nào đang phụ thuộc vào migration
- Không coi task là `Done` nếu schema đổi nhưng report/test guide chưa ghi migration note.

## Git

- Không commit/push nếu user chưa yêu cầu.
- Trước report cuối task/phase, lấy trạng thái thay đổi nếu repo có Git.
- Nếu Git báo `dubious ownership`, không tự chạy `git config --global --add safe.directory` khi user chưa cho phép; ghi command đề xuất và lỗi chính trong report.
- Không revert thay đổi không do mình tạo.
