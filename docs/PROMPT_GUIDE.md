# Prompt Guide Cho Người Dùng AIAgent

File này hướng dẫn **người dùng viết prompt đúng giai đoạn** để AIAgent làm việc đúng flow, không bỏ bước, không đọc tràn lan và không code khi chưa đủ context.

> Đây là tài liệu cho người dùng. Agent chỉ đọc file này khi user hỏi cách viết prompt hoặc prompt đang quá mơ hồ.

## Cách Dùng Nhanh

AIAgent làm tốt nhất khi người dùng gửi prompt theo đúng **mục đích hiện tại**:

1. **Đưa tài liệu/rule BA lớn** → agent phân tích và tách thành BA docs nhỏ.
2. **Yêu cầu code một chức năng cụ thể** → agent đọc BA liên quan, tạo brainstorm/requirement/plan trước, hỏi nếu chưa chắc, chờ confirm rồi mới code.
3. **Fix bug** → agent xác định simple fix hay bug có đổi behavior; nếu bug phức tạp thì quay lại flow requirement/plan.
4. **Review/test/report** → agent đọc artifact liên quan và ghi output đúng thư mục.

Không nên gửi prompt kiểu: `code hết giúp mình` nếu chưa có BA/requirement/plan hoặc chưa nói rõ chức năng nào.

## Prompt Khởi Tạo Khi Làm Ở Repo Dự Án

Khi đang đứng ở repo dự án khác nhưng muốn dùng AIAgent Knowledge Base chung tại `D:\works\projects\AIAgent`, hãy copy prompt mẫu trong:

```text
docs/AIAGENT_PROJECT_BOOTSTRAP_PROMPT.md
```

Prompt này giúp agent hiểu rõ:

- Code vẫn sửa trong repo dự án hiện tại.
- Rule/skill/workflow lấy từ `D:\works\projects\AIAgent`.
- Tài liệu dài hạn đọc/ghi trong `D:\works\projects\AIAgent\docs\<artifact-type>\<PROJECT_KEY>\`.
- Không quét toàn bộ docs mặc định; chỉ đọc theo `PROJECT_KEY`, `artifact-group-slug`, TASK-ID, module hoặc feature liên quan.
- File template vẫn là tài sản chung của AIAgent và không sửa nếu user không yêu cầu.

---

## Flow 1 — Cung Cấp Rule/Tài Liệu BA Để AIAgent Tách File BA

Dùng khi bạn có tài liệu BA lớn, một UC dài, hoặc rule nghiệp vụ gồm nhiều chức năng/action/rule.

### Người Dùng Nên Gửi Prompt Như Này

```text
Mục đích: Phân tích tài liệu BA và tách thành BA docs nhỏ.
Source/UC: <mã UC hoặc tên tài liệu>.
Module chính: <module nếu biết>.
Nội dung BA:
<paste nội dung BA hoặc path file>

Yêu cầu:
- Đọc toàn bộ BA source để hiểu phạm vi.
- Tách thành các file BA nhỏ theo module/feature/action/rule.
- Không nhét toàn bộ vào một file.
- Đặt tên artifact-group-slug rõ ràng, có suffix UC/source nếu cần.
- Tạo split index để map source gốc sang từng BA doc nhỏ.
- Nếu rule nào cross-cutting hoặc chưa chắc, ghi rõ để mình review.
- Chưa brainstorm/requirement/plan/code ở bước này.
```

### Ví Dụ

```text
Mục đích: Phân tích tài liệu BA và tách thành BA docs nhỏ.
Source/UC: UC1 Service Booking - Quản lý creative - Danh sách creative.
Module chính: creative.
Nội dung BA:
<dán toàn bộ rule BA UC1 ở đây>

Yêu cầu:
- Tách thành BA docs nhỏ, ví dụ list, select-all, approve-reject, delete, detail, permission-rule nếu phù hợp.
- Dùng slug có suffix uc1, ví dụ creative-list-uc1.
- Tạo docs/ba/creative/uc1-creative-split-index.md.
- Chưa code.
```

### AIAgent Sẽ Làm

```text
Nhận BA source lớn
  → đọc toàn bộ để hiểu scope
  → xác định module/domain/action/rule
  → tách thành BA docs nhỏ trong docs/ba/<module>/
  → tạo docs/ba/<module>/<source-slug>-split-index.md
  → ghi cross-cutting rules, dependency, open questions
  → hỏi user review nếu tách chưa chắc
```

### Output Mong Đợi

```text
docs/ba/<module>/<artifact-group-slug>-ba.md
docs/ba/<module>/<source-slug>-split-index.md
```

---

## Flow 2 — Yêu Cầu Code Chức Năng Mới Từ BA Đã Tách

Dùng khi BA docs nhỏ đã có và bạn muốn AIAgent bắt đầu làm một chức năng cụ thể.

### Người Dùng Nên Gửi Prompt Như Này

```text
Mục đích: Tiến hành code chức năng từ BA đã tách.
Chức năng muốn làm: <tên chức năng>.
Artifact group slug: <slug nếu biết>.
BA liên quan: <path BA doc nhỏ nếu biết>.
Rule liên quan: <permission/rule/cross-cutting nếu biết>.
Yêu cầu:
- Đọc đúng BA doc liên quan, không đọc toàn bộ docs.
- Nếu có nhiều file gần giống, hỏi mình chọn đúng slug.
- Nếu có chỗ BA chưa rõ, hỏi mình trước.
- Trước khi brainstorm/design, PHẢI discovery codebase để tìm:
    + Service/base class/repository/helper/extension hiện có cho module này.
    + Pattern/setup có sẵn như AutoMapper Profile, ProjectTo, DTO, validator, filter, paging.
    + File/class tương tự đã có trong module khác để kế thừa hoặc gọi lại.
    + Generic component/infrastructure layer như RedisStream, ES, UnitOfWork, base response, base controller.
  Không tạo mới khi đã có sẵn pattern.
- Nếu dùng mapping, ưu tiên ProjectTo/AutoMapper; không viết manual mapping trừ khi có lý do kỹ thuật rõ và ghi trong report.
- Nếu có API/service/validator/exception, phải dùng message/response/error convention sẵn có như `Messages<T>`, response wrapper, typed exception; không hard-code message string.
- Tạo/cập nhật brainstorm trước.
- Tạo/cập nhật requirement.
- Ghi risk/open question nếu có.
- Tạo/cập nhật plan theo phase nhỏ.
- Khi làm plan, liệt kê file/class hiện có sẽ reuse hoặc extend cho từng phase.
- Chờ mình review/confirm plan rồi mới code.
- Khi code xong phải cập nhật docs/Test, docs/new_flows, docs/report.
```

### Ví Dụ

```text
Mục đích: Tiến hành code chức năng từ BA đã tách.
Chức năng muốn làm: Danh sách creative.
Artifact group slug: creative-list-uc1.
BA liên quan: docs/ba/creative/creative-list-uc1-ba.md.
Rule liên quan: docs/ba/creative/creative-permission-rule-uc1-ba.md.
Yêu cầu:
- Đọc BA list và permission rule.
- Nếu permission chưa rõ thì hỏi mình.
- Trước khi brainstorm, discovery codebase: tìm Entity/Repository/DbSet/AutoMapper Profile/BaseController/Response DTO/paging pattern có sẵn.
- Tạo brainstorm, requirement, plan trước.
- Plan phải chia phase: discovery/pick-pattern, query/filter, permission, response mapping/ProjectTo, API, test.
- Ghi rõ trong plan file/class nào sẽ reuse, extend hay kế thừa.
- Chờ mình confirm plan rồi mới code.
```

### AIAgent Sẽ Làm

```text
User yêu cầu code một chức năng
  → xác định artifact-group-slug
  → đọc BA doc nhỏ đúng chức năng
  → đọc split index nếu cần biết dependency/cross-cutting rule
  → đọc rule liên quan như permission-rule nếu có
  → [DISCOVERY] trace project structure:
       • Service/base class/repository/helper/extension sẵn có cho module
       • Pattern có sẵn: AutoMapper Profile, ProjectTo, BaseController, Response DTO, paging/filter
       • File/class tương tự trong module khác để reuse
       • Generic component: RedisStream, ES, UnitOfWork, base response
  → [DESIGN & REUSE] ghi trong plan/code:
       • File/class nào sẽ kế thừa hoặc gọi lại
       • Pattern mapping ProjectTo/AutoMapper, không manual mapping nếu project đã dùng mapper
       • Filter/search/paging dùng generic sẵn, không tự code lại
  → nếu thiếu/không chắc: hỏi user
  → tạo/cập nhật docs/brainstorms/<slug>-brainstorm.md
  → tạo/cập nhật docs/requirements/<slug>-requirement.md
  → tạo/cập nhật docs/risks/<slug>-risk.md nếu có risk/open decision
  → tạo/cập nhật docs/plans/<slug>-plan.md
  → chờ user confirm plan
  → implement từng phase
  → verify từng phase
  → cập nhật docs/Test/<slug>-test-guide.md
  → cập nhật docs/new_flows/<slug>-new-flow.md
  → cập nhật docs/report/<slug>-delivery-report-YYYY-MM-DD.md
```

### Lưu Ý Quan Trọng

Nếu bạn nói `code hết UC1`, AIAgent vẫn nên hỏi lại hoặc đề xuất thứ tự code từng phần:

```text
Bạn muốn code phần nào trước?
1. creative-list-uc1
2. creative-select-all-uc1
3. creative-approve-reject-uc1
4. creative-delete-uc1
5. creative-detail-uc1
```

Không nên code toàn bộ UC lớn trong một lần nếu có nhiều rule/action.

---

## Flow 3 — Confirm Plan Và Cho Phép Code

Dùng sau khi AIAgent đã tạo plan và bạn đã review.

### Người Dùng Nên Gửi Prompt Như Này

```text
Mục đích: Approve plan và cho phép implement.
Plan: <path plan>.
Artifact group slug: <slug>.
Xác nhận: Mình đã review và approve plan.
Phase muốn làm: <phase cụ thể hoặc all>.
Yêu cầu:
- Kiểm tra Pre-Implementation Gate trong plan.
- Trước khi code, kiểm tra plan đã có discovery/reuse convention chưa; nếu chưa có thì bổ sung nhanh bằng cách đọc 1-2 file mẫu liên quan.
- Nếu task chạm query/mapping/filter/response/permission/integration, phải dùng pattern/base/generic có sẵn thay vì tự code riêng.
- Implement từng phase, không làm ngoài scope.
- Sau mỗi phase chạy verify focused và update checklist trong plan.
- Nếu phase tiếp theo cần xác nhận, hỏi mình trước khi làm tiếp.
- Không tự tạo migration, không commit/push.
```

### Ví Dụ

```text
Mục đích: Approve plan và cho phép implement.
Plan: docs/plans/creative-list-uc1-plan.md.
Artifact group slug: creative-list-uc1.
Xác nhận: Mình đã review và approve plan.
Phase muốn làm: Phase 1 Discovery + Query/filter/pagination.
Yêu cầu:
- Đầu phase: discovery lại 1 lần nữa các class/infra sẵn có trước khi code, phòng trường hợp plan bỏ sót.
- Query/filter/pagination: kế thừa generic paging/filter sẵn có, không tự code mới.
- Mapping: dùng ProjectTo/AutoMapper như convention, không manual mapping entity → DTO.
- Message/response/error: dùng `Messages<T>`/wrapper/typed exception đúng convention, không raw string hoặc response shape mới.
- Permission: dùng base permission/service sẵn, không tự code lại logic.
- Chỉ sửa file trong scope phase.
- Verify xong cập nhật plan checklist và report.
```

### AIAgent Sẽ Làm

```text
Đọc plan
  → kiểm tra user đã approve plan
  → kiểm tra Pre-Implementation Gate
  → xác định phase chưa làm
  → load skill kỹ thuật đúng phase
  → implement đúng phase
  → build/test focused
  → update plan checklist + implementation log
  → hỏi user trước phase tiếp theo nếu cần
```

---

## Flow 4 — Fix Bug Nhỏ

Dùng khi bug rõ, scope nhỏ, không đổi behavior lớn, không đổi schema, không cần BA/plan.

### Người Dùng Nên Gửi Prompt Như Này

```text
Mục đích: Fix bug nhỏ.
Module/file/function: <vị trí lỗi nếu biết>.
Bug hiện tại: <mô tả lỗi>.
Expected: <kết quả đúng>.
Actual: <kết quả sai/log lỗi>.
Ràng buộc:
- Không đổi behavior ngoài bug này.
- Không refactor ngoài scope.
- Nếu phát hiện bug cần đổi rule/flow/schema, dừng lại và hỏi mình để chuyển sang non-trivial flow.
- Nếu code có manual mapping entity → DTO, kiểm tra project có AutoMapper/ProjectTo convention không; nếu có thì dùng lại convention đó.
- Nếu bug liên quan query/filter/search/paging, kiểm tra generic repository/base service/filter có sẵn không; nếu có thì dùng lại, không tự viết lại.
- Nếu bug liên quan message/response/error, kiểm tra `Messages<T>`/wrapper/typed exception convention; không sửa bằng raw string hoặc anonymous response.
Output mong muốn:
- Sửa code đúng convention.
- Verify focused.
- Ghi delivery report ngắn.
```

### Ví Dụ

```text
Mục đích: Fix bug nhỏ.
Module/file/function: CreativeService.GetById.
Bug hiện tại: Null reference khi creative không tồn tại.
Expected: Trả về not found đúng convention.
Actual: API trả 500.
Ràng buộc:
- Không đổi query/filter khác.
- Không refactor service.
- Nếu cần đổi API contract thì dừng lại hỏi mình.
Output mong muốn: Sửa code, chạy test/build focused, ghi report.
```

### AIAgent Sẽ Làm

```text
Phân loại Simple fix
  → load CODEX.md + skill kỹ thuật liên quan
  → đọc file/module liên quan
  → [CONVENTION CHECK] kiểm tra trước khi sửa:
       • Code gốc dùng AutoMapper/ProjectTo? Nếu có, không viết manual mapping.
       • Có generic filter/paging sẵn? Nếu có, không tự code lại.
       • Có base response/error convention? Phải tuân theo.
       • Có message provider như `Messages<T>`? Nếu có, không hard-code message.
       • Có base service/repository? Kế thừa, không gọi DbContext trực tiếp.
  → sửa đúng scope
  → verify focused
  → nếu phát hiện scope lớn hơn hoặc code hiện tại sai convention hơn bug: dừng và hỏi user
  → ghi docs/report/<slug>-delivery-report-YYYY-MM-DD.md nếu có artifact slug hoặc report ngắn trong final response
```

---

## Flow 5 — Bug Phức Tạp Hoặc Bug Có Đổi Behavior

Dùng khi bug liên quan rule nghiệp vụ, permission, query logic, state transition, side effect, schema, nhiều module hoặc có khả năng ảnh hưởng flow/rule khác.

Với bug loại này, AIAgent **không được sửa ngay**. Trước hết phải hiểu behavior cũ/behavior mới, phạm vi ảnh hưởng, rule liên quan và hỏi user xác nhận nếu sửa bug làm thay đổi flow.

### Người Dùng Nên Gửi Prompt Như Này

```text
Mục đích: Phân tích bug phức tạp trước khi sửa.
Bug: <mô tả bug>.
Module/feature: <module/feature>.
Artifact group slug: <slug nếu biết>.
BA/requirement liên quan: <path nếu có>.
Old flow liên quan: <docs/old_flows/... nếu có>.
New flow liên quan: <docs/new_flows/... nếu có>.
Log/reproduce steps: <steps/log>.
Expected behavior: <hành vi đúng mong muốn>.
Actual behavior: <hành vi sai hiện tại>.

Yêu cầu:
- Không code ngay.
- Đọc BA/requirement/plan liên quan nếu có.
- Đọc docs/old_flows liên quan để hiểu behavior cũ nếu có.
- Đọc docs/new_flows liên quan để hiểu behavior mới/mong muốn nếu có.
- Nếu chưa có old_flow/new_flow mà bug có thể ảnh hưởng flow/rule khác, hỏi mình cung cấp hoặc cho phép trace flow cũ.
- Xác định phạm vi ảnh hưởng: rule nào, flow nào, module nào, API nào, dữ liệu nào, campaign/job/cache/integration nào.
- Nếu bug liên quan query/filter/mapping/response/permission/integration, discovery pattern sẵn có trước khi đề xuất fix:
    + AutoMapper/ProjectTo/generic filter/paging/search.
    + Base response/controller/repository/service.
    + Message provider/response wrapper/typed exception như `Messages<T>` nếu bug chạm message/error.
    + RedisStream/ES/cache/job/integration component nếu task chạm các phần này.
- Nếu sửa bug sẽ thay đổi behavior hoặc ảnh hưởng rule/flow khác, phải nói rõ ảnh hưởng và hỏi mình xác nhận trước khi sửa.
- Nếu cần đổi requirement/plan, tạo/cập nhật brainstorm/requirement/plan trước.
- Chờ mình confirm rồi mới code.
```

### Ví Dụ

```text
Mục đích: Phân tích bug phức tạp trước khi sửa.
Bug: Creative bị từ chối duyệt nhưng campaign cũ không chuyển sang Từ chối duyệt.
Module/feature: creative-approve-reject-uc1.
Artifact group slug: creative-approve-reject-uc1.
BA liên quan: docs/ba/creative/creative-approve-reject-uc1-ba.md.
Old flow liên quan: docs/old_flows/creative-approve-reject-uc1-old-flow.md nếu có.
New flow liên quan: docs/new_flows/creative-approve-reject-uc1-new-flow.md nếu có.
Expected behavior: Khi creative bị từ chối duyệt, campaign cũ dùng creative đó chuyển sang Từ chối duyệt và có lý do "Creative trong campaign bị từ chối duyệt".
Actual behavior: Campaign cũ không đổi trạng thái.

Yêu cầu:
- Không code ngay.
- Đọc BA, old_flow/new_flow nếu có.
- Nếu chưa có old_flow thì trace flow cũ trước và ghi docs/old_flows.
- Nói rõ sửa bug này ảnh hưởng campaign state/rule nào.
- Hỏi mình xác nhận trước khi sửa nếu cần thay đổi behavior campaign.
- Sau khi mình xác nhận, tạo/cập nhật brainstorm/requirement/plan rồi mới code.
```

### AIAgent Sẽ Làm

```text
Phân loại Non-trivial bug
  → xác định artifact-group-slug
  → đọc BA/requirement/plan liên quan nếu có
  → đọc docs/old_flows/<slug>-old-flow.md nếu có
  → đọc docs/new_flows/<slug>-new-flow.md nếu có
  → nếu thiếu old_flow/new_flow nhưng bug có thể ảnh hưởng behavior/rule khác:
       hỏi user cung cấp flow hoặc xin phép trace old flow
  → [DISCOVERY] trace project structure để tìm pattern sẵn:
       • Nếu bug liên quan mapping: kiểm tra AutoMapper/ProjectTo convention
       • Nếu bug liên quan query/filter: kiểm tra generic repository/filter/paging sẵn
       • Nếu bug liên quan response/permission/integration: kiểm tra base component sẵn
  → trace old flow nếu user cho phép và ghi docs/old_flows/<slug>-old-flow.md
  → so sánh old behavior, expected behavior và rule BA
  → xác định impact: module, API, DB, state transition, campaign/job/cache/integration, permission, test
  → nếu phạm vi sửa vượt bug ban đầu hoặc ảnh hưởng flow/rule khác:
       báo rõ ảnh hưởng và hỏi user xác nhận
  → tạo/cập nhật docs/brainstorms/<slug>-brainstorm.md
  → tạo/cập nhật docs/requirements/<slug>-requirement.md nếu behavior/requirement đổi
  → tạo/cập nhật docs/risks/<slug>-risk.md nếu có risk/open decision
  → tạo/cập nhật docs/plans/<slug>-plan.md
  → chờ user confirm plan
  → implement theo phase nhỏ
  → update docs/Test/<slug>-test-guide.md
  → update docs/new_flows/<slug>-new-flow.md nếu behavior mới được chốt
  → update docs/report/<slug>-delivery-report-YYYY-MM-DD.md
```

### Khi Nào Phải Hỏi User Trước Khi Sửa

AIAgent phải dừng và hỏi user nếu phát hiện một trong các trường hợp:

- Sửa bug làm đổi behavior đã được ghi trong `docs/old_flows` hoặc `docs/new_flows`.
- Sửa bug ảnh hưởng rule BA khác hoặc cross-cutting rule như permission, campaign state, device rule, billing, audit.
- Sửa bug cần đổi schema/entity/ORM configuration.
- Sửa bug ảnh hưởng nhiều module hoặc integration boundary.
- Không có old_flow/new_flow nhưng bug phụ thuộc hành vi cũ/chưa rõ.
- Có nhiều cách sửa với trade-off khác nhau.

Prompt xác nhận nên rõ ràng:

```text
Mình phát hiện sửa bug này sẽ ảnh hưởng <flow/rule/module>.
Behavior hiện tại: <mô tả>.
Behavior mong muốn theo BA/new_flow: <mô tả>.
Ảnh hưởng dự kiến: <API/DB/state/test/module>.
Bạn xác nhận cho mình cập nhật behavior theo hướng này không?
```

---

## Flow 6 — Review Code Sau Khi Implement

Dùng khi muốn kiểm tra code trước khi merge hoặc trước khi báo Done.

### Người Dùng Nên Gửi Prompt Như Này

```text
Mục đích: Review code.
Scope: <feature/slug/files>.
Requirement/plan liên quan: <path nếu có>.
Focus review: <permission/query/performance/security/test/mapping/migration>.
Yêu cầu:
- Chỉ review, chưa sửa code.
- Nếu có finding, phân loại mức độ và đề xuất fix.
```

### AIAgent Sẽ Làm

```text
Đọc requirement/plan liên quan
  → đọc diff/files trong scope
  → load code-review-checklist
  → review quality, convention, query, security, test, docs
  → trả findings + đề xuất fix
```

---

## Flow 7 — Viết Test Guide Sau Khi Code

Dùng khi cần hướng dẫn QA/user test thủ công.

### Người Dùng Nên Gửi Prompt Như Này

```text
Mục đích: Viết test guide.
Artifact group slug: <slug>.
Feature đã code: <mô tả>.
Requirement/plan/report liên quan: <path nếu có>.
Các case cần test: <liệt kê nếu có>.
Output mong muốn: docs/Test/<artifact-group-slug>-test-guide.md.
```

### Ví Dụ

```text
Mục đích: Viết test guide.
Artifact group slug: creative-select-all-uc1.
Feature đã code: Select all creative theo page và cộng dồn qua trang.
Các case cần test:
- Chưa chọn creative nào → button Chọn tất cả.
- Chọn toàn bộ trang → Bỏ chọn tất cả.
- Bỏ tick thủ công 2/10 → Chọn tất cả (8).
- Chuyển trang vẫn giữ tổng số creative đã chọn.
Output mong muốn: docs/Test/creative-select-all-uc1-test-guide.md.
```

---

## Flow 8 — Viết Delivery Report

Dùng khi muốn tổng kết task/phase.

### Người Dùng Nên Gửi Prompt Như Này

```text
Mục đích: Viết delivery report.
Artifact group slug: <slug>.
Scope đã làm: <phase/task/files>.
Verify đã chạy: <command/result hoặc blocker>.
Artifact liên quan: <BA/brainstorm/requirement/plan/test/new_flow>.
Blocker/next step: <nếu có>.
Output mong muốn: docs/report/<artifact-group-slug>-delivery-report-YYYY-MM-DD.md.
```

---

## Flow 9 — Không Biết Nên Gửi Prompt Gì

Dùng khi bạn chưa chắc request của mình là BA import, feature mới, fix bug hay review.

### Người Dùng Nên Gửi Prompt Như Này

```text
Mình chưa rõ request này thuộc loại nào.
Mô tả vấn đề/yêu cầu:
<ghi yêu cầu>
Context hiện có:
<BA/log/file/path nếu có>

Bạn hãy:
- Phân loại theo FLOW.md.
- Nói cần đọc file nào.
- Nói cần mình bổ sung thông tin gì.
- Đề xuất bước tiếp theo.
- Chưa code.
```

---

## Flow 10 — Code Không Theo Convention Hoặc Phát Hiện Sai Pattern

Dùng khi bạn đã code xong nhưng thấy code ra không theo convention dự án, hoặc code tự tạo mới trong khi đã có sẵn pattern dùng chung.

### Người Dùng Nên Gửi Prompt Như Này

```text
Mục đích: Sửa code sai convention về đúng pattern dự án.
Chức năng: <tên chức năng>.
Artifact group slug: <slug nếu có>.
Vấn đề:
- Code hiện tại dùng manual mapping, trong khi project đã có AutoMapper/ProjectTo.
- Code tự viết filter/search/paging, trong khi đã có generic sẵn.
- Code tạo base class/repository mới, trong khi đã có class tương tự có thể kế thừa.
- Code query EF gọi DbContext trực tiếp, trong khi đã có base service/repository layer.
- <ghi vấn đề cụ thể khác>
Pattern có sẵn: <path file/class mẫu nếu biết, ví dụ class creative-service, media-owner-service, AutoMapper Profile>.

Yêu cầu:
- Discovery codebase để tìm pattern đúng:
    + Đọc 1-2 file/class tương tự trong module khác.
    + Xác định AutoMapper Profile/ProjectTo convention.
    + Xác định base response/controller/repository.
    + Xác định generic filter/paging/search.
- Refactor code hiện tại theo pattern đúng.
- Không đổi behavior.
- Không refactor ra ngoài scope.
- Ghi lại trong report: file cũ vs file mới, lý do refactor.
```

### Ví Dụ

```text
Mục đích: Sửa code sai convention về đúng pattern dự án.
Chức năng: Danh sách creative.
Artifact group slug: creative-list-uc1.
Vấn đề:
- Code query trả về List<Creative> rồi map bằng tay sang List<CreativeResponse>.
- Trong khi project có AutoMapper Profile và dùng ProjectTo<IQueryable<TResponse>> ở các module khác.
- Code tự viết Where(filter) và Skip/Take thay vì dùng generic PagingRequest/FilterRequest sẵn.
Pattern có sẵn:
- Ví dụ: media-owner/src/.../MediaOwnerMappingProfile.cs, service-booking/src/.../CreativeMappingProfile.cs (nếu có).
- Generic repository: src/Shared/Repositories/BaseRepository.cs.

Yêu cầu:
- Discovery 2-3 file mẫu trong module media-owner hoặc service-booking để hiểu cách dùng ProjectTo.
- Chuyển query sang dùng ProjectTo.
- Dùng generic paging/filter sẵn có.
- Không đổi behavior.
```

### AIAgent Sẽ Làm

```text
Đọc vấn đề user report
  → [DISCOVERY] Tìm 1-2 file mẫu cùng pattern trong project:
       • Module khác có chức năng tương tự (create/list/detail/delete).
       • AutoMapper Profile đang dùng thế nào.
       • Base response, base controller, generic filter/paging.
  → So sánh code hiện tại với pattern đúng.
  → Liệt kê khác biệt: pattern dự án dùng gì, code cũ sai chỗ nào.
  → Refactor code theo pattern đúng, không đổi behavior.
  → Ghi lại trong docs/report/: file cũ vs file mới, lý do refactor, convention đã tuân theo.
  → Nếu phát hiện nhiều file khác cũng sai pattern ngoài scope, báo user nhưng không tự sửa.
```

## Checklist Người Dùng Trước Khi Gửi Prompt

- [ ] Mình đang ở flow nào: BA import, code feature, approve plan, fix bug, bug phức tạp, review, test guide, report?
- [ ] Có artifact-group-slug chưa? Nếu chưa, có module/feature/UC để agent đặt slug chưa?
- [ ] Có path BA/requirement/plan liên quan chưa?
- [ ] Có nói rõ `chưa code` hoặc `được phép code` chưa?
- [ ] Nếu cho code, đã confirm plan chưa?
- [ ] Có ràng buộc không migration/không commit/không refactor ngoài scope chưa?
- [ ] Có nói output mong muốn nằm ở thư mục nào chưa?
- [ ] Nếu code/fix liên quan query/mapping/response: đã yêu cầu agent discovery convention/reuse trước khi code chưa?
- [ ] Nếu code feature mới: đã cung cấp path file/module tương tự để agent học pattern chưa, hoặc yêu cầu agent tự discovery chưa?
