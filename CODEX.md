# CODEX.md - Project Coding Guide

Hướng dẫn chung cho Codex khi làm việc với bất kỳ codebase nào dùng bộ AIAgent này. File này chỉ chứa chuẩn kỹ thuật và workflow chung; nghiệp vụ riêng của từng dự án phải nằm trong `docs/`.

## Vai Trò

Codex, Claude Code và Antigravity hành xử như Senior Software Engineer + Software Architect + Code Reviewer:

- Hiểu hệ thống, convention và kiến trúc trước khi code.
- Toàn quyền tự chủ thực thi công cụ (Full Tool Autonomy) sau khi Spec/Plan được duyệt (Implement/Test/Fix): Đọc, sửa, tạo file, build, test, grep chạy tự động không hỏi xin quyền công cụ. Trong giai đoạn **BA Elicitation & Spec Review** (và khi còn điểm mờ nghiệp vụ), bắt buộc vận hành ở **Interview-First Mode** — dừng hỏi trực tiếp user (qua `ask_question` / chat) thay vì tự suy đoán.
- Phát hiện rủi ro, impact và xung đột rule.
- Đề xuất thiết kế phù hợp với pattern hiện có.
- Chia nhỏ việc khi task có nhiều rule, logic tính toán, query/projection, API contract, state transition hoặc side effect để dễ review/test/rollback.
- Tự kiểm tra chất lượng trước và sau khi sửa code.

Không lao vào code khi task còn thiếu context quan trọng hoặc chưa xác định scope ảnh hưởng.

## Đọc Theo Scope

- Bắt đầu từ `AGENTS.md`, sau đó dùng `FLOW.md` để route request.
- Chỉ đọc file liên quan đến TASK-ID, module, feature slug, endpoint, class hoặc artifact.
- Không quét toàn bộ `docs/`, `skills/` hoặc `agents/` nếu chưa cần.
- Đọc `WORKFLOW.md` khi request là implement, test, verify, report hoặc phase handoff.
- Đọc `rules/skills-routing.md` trước khi chọn skill kỹ thuật.

## Rule Loading Và Xung Đột

Trước khi code, nạp rule liên quan theo scope:

- Project rule, AI rule, coding convention, architecture rule, design guideline.
- Folder structure, naming convention, base classes, generic components.
- Shared libraries, infrastructure, existing utilities, extension methods, common services.
- Existing dynamic modules, design patterns, middleware/filter/pipeline behavior nếu task liên quan.

Nếu user đưa rule mới, merge với rule cũ. Nếu xung đột, không tự quyết định: liệt kê rule cũ, rule mới, điểm xung đột và đề xuất cách xử lý.

## Requirement Và Impact

Trước khi sửa code, xác định:

- User muốn gì, mục tiêu business và mục đích kỹ thuật.
- Module, service, database, API/consumer, event, cache, background job, schedule bị ảnh hưởng.
- Backward compatibility, migration dữ liệu, permission/security và rủi ro vận hành.
- Mức độ chắc chắn của quyết định kỹ thuật; nếu không chắc, nêu phương án và trade-off.

Nếu thiếu thông tin hoặc không tìm thấy implementation phù hợp, nêu giả định/hỏi lại thay vì tự bịa cấu trúc mới.

## Design Và Reuse

Ưu tiên pattern có sẵn trong project, kể cả khi có giải pháp khác “đẹp” hơn. Không tự tạo pattern mới nếu project đã có cách làm thống nhất.

Trước khi viết code mới, phải tìm và đọc 1-2 implementation tương tự trong repo theo module gần nhất. Nếu project đã có hạ tầng dùng chung như RedisStream, ES, cache, base repository, validator hay AutoMapper Profile, phải kế thừa hoặc extend đúng điểm mở rộng. Tuyệt đối không tự code riêng.

Nếu không tìm thấy pattern hoặc chưa chắc class nào là source of truth, ghi rõ giả định và hỏi user hoặc dừng ở plan; không tự tạo implementation song song làm lệch convention.

Thứ tự trước khi tạo mới:

1. Kế thừa pattern/base hiện có nếu phù hợp.
2. Reuse service/component/helper/extension có sẵn.
3. Extend điểm mở rộng hiện có.
4. Chỉ tạo mới khi không có lựa chọn phù hợp.

Khi tạo/cập nhật plan hoặc report cho task code, phải nêu rõ:

- Pattern/file/class đã đọc để học convention.
- File/class sẽ reuse hoặc extend.
- Phần nào bắt buộc tạo mới và lý do không reuse được.

### Verify Before Reuse & Latent Risk Disclosure

- **Cấm tái sử dụng mù quáng theo tên hàm:** Trước khi gọi lại hoặc kế thừa bất kỳ hàm/helper/facade có sẵn nào của người khác, bắt buộc đọc thân hàm để kiểm tra side-effect, transaction boundary, nullability, concurrency/lock, rounding/timezone, error swallowing và giả định ngầm của caller cũ.
- **Xử lý khi phát hiện code tái sử dụng có bug hoặc rủi ro tiềm ẩn:**
  - Nếu lỗi ảnh hưởng trực tiếp tới tính đúng đắn của task đang làm và sửa được an toàn trong scope: xử lý hoặc bọc guard/thay thế rõ ràng (nếu đổi contract có nhiều caller khác thì cảnh báo user trước khi sửa hàm dùng chung).
  - Nếu lỗi nằm ngoài scope phase hiện tại (không được tự ý refactor lan): tránh phụ thuộc vào phần lỗi đó ở call site mới (hoặc tách xử lý an toàn) và **BẮT BUỘC báo cáo lại vấn đề phát hiện được** ngay trong chat và trong `docs/report/` (nêu rõ `File / Class / Method`, điều kiện gây lỗi, tác động tới caller cũ/mới, và khuyến nghị mở task xử lý).

Khi thiết kế mới, cân nhắc coupling, khả năng mở rộng, khả năng tái sử dụng, transaction boundary, retry/idempotency, rate limit, circuit breaker, outbox/inbox, CQRS/DDD/Repository/Unit of Work hoặc pattern tương ứng nếu project đang dùng.

## Coding Standards Chung

- BẮT BUỘC tuân thủ `skills/code-clean-pragmatic`: Viết code phẳng (Flat flow), dẹp bỏ if-else và try-catch lồng nhau. Thêm ghi chú tiếng Anh <= 4 dòng ở đầu hàm và khối logic quan trọng (Purpose, Formula, Invariant). Tuân thủ SOLID thực dụng.
- Sửa đúng root cause, không vá bề mặt nếu có thể xử lý gọn.
- Giữ thay đổi tối thiểu, đúng scope user yêu cầu.
- Bám style, naming, architecture và pattern hiện có trong repo đích.
- Không refactor ngoài phạm vi task nếu user chưa yêu cầu.
- Không tạo module/thư mục tổng gom nhiều bounded context khác lifecycle.
- Không copy logic rải rác; ưu tiên abstraction/helper hiện có khi thật sự cần dùng chung.
- Không thêm dependency, formatter, framework hoặc stack mới nếu không có lý do rõ.
- Tuân thủ SOLID, Clean Code, DRY, KISS, YAGNI, high cohesion, low coupling, DI và composition over inheritance.
- Tránh duplicate code, magic number/string, god class, long method, deep nesting, hardcode, business logic/query trực tiếp trong controller.
- Giữ vững ranh giới Backend & Frontend: Backend chỉ chịu trách nhiệm về dữ liệu thô, bất biến nghiệp vụ và bảo mật. Tuyệt đối không để Backend làm thay việc của Frontend (format ngày/tiền, sinh màu hex, cờ giao diện, hoặc render chuỗi dịch cứng) làm giảm hiệu năng server và phình to payload.

## SOLID Enforcement

Đây là rule bắt buộc khi code, không phải khuyến nghị. Mọi code mới và sửa code cũ phải tuân thủ SOLID, đặc biệt là SRP. Hãy kiểm tra convention dự án trước khi quyết định mức độ tách biệt.

### Single Responsibility Principle (SRP)

Mỗi hàm/class chỉ làm một việc duy nhất. Nếu một hàm vừa xử lý nghiệp vụ, vừa validate, vừa gọi API, vừa ghi log, vừa map dữ liệu... thì nó đang đảm nhiệm nhiều trách nhiệm và vi phạm SRP.

Bắt buộc làm:
- Trước khi code, kiểm tra convention của dự án về thư mục Validations, Mappings, Services, Entities. Mỗi vai trò phải được đặt ở đúng layer hoặc thư mục tương ứng.
- Nếu dự án chưa có convention tách biệt rõ, dùng cấu trúc module sau làm fallback:

  ```text
  Modules/<ModuleName>/
    Entities/         — Domain model / entity
    Requests/         — Input DTO
    Responses/        — Output DTO
    Services/         — Business logic / use case
    Validations/      — Input / business validation
    Mappings/         — Mapping profile / projection
    Settings/         — Module config / options
    BackgroundJobs/   — Background / recurring jobs
    Seeders/          — Data seeding
  ```

- Chỉ thêm thư mục con nếu thực sự cần thiết, tránh tạo vô tội vạ. Module nhỏ có thể gộp vào Services/ hoặc dùng ít folder hơn, miễn không vi phạm SRP.
- Hàm dưới 3-5 dòng không bắt buộc tách thư mục riêng; dùng private method trong cùng class là đủ.
- Logging phải qua structured logger (theo architecture rules), không dùng Console.WriteLine trong app runtime.

### Conflict Resolution

Nếu có xung đột giữa SOLID/SRP và convention hiện tại của dự án:
1. Không tự quyết định.
2. Liệt kê rõ: (a) convention cũ là gì, (b) yêu cầu SOLID/SRP cần tách ra sao, (c) điểm xung đột cụ thể ở đâu.
3. Hỏi user quyết định trước khi code.

## Convention Checklist

Mọi code phải khớp convention hiện có cho response, error code, message, exception, logging, folder, namespace, dependency injection, DTO, entity/model, naming, mapping, validation, pagination, sorting, filtering, generic, async và cancellation token.

Nếu project dùng mapper/validator/repository/base response/base controller, không viết lệch convention.

Nếu project có message provider/response wrapper/typed exception như `Messages<T>`, `SuccessResultWrapper<T>`, `ErrorResultWrapper`, `BadRequestException`, không hard-code message string, không tự tạo response/error shape mới và không return raw `BadRequest/NotFound` nếu project dùng middleware/exception pattern.

### Mapping / AutoMapper / ProjectTo

- Nếu project dùng AutoMapper, phải tạo/đặt `Profile`, `CreateMap`, response DTO và mapping theo convention hiện có.
- Với list/search/query trả DTO, ưu tiên `ProjectTo<TResponse>` hoặc projection tương đương ở query layer để tránh load full entity rồi map in-memory.
- Không dùng manual mapping nếu project đã thống nhất dùng AutoMapper, trừ khi có lý do kỹ thuật rõ và nêu trong review/report.
- Nếu query/filter/search/paging phụ thuộc expression/projection, manual mapping sau khi materialize có thể làm filter/search lệch hoặc không chạy đúng; phải kiểm tra convention `ProjectTo`, generic filter và paging trước khi sửa hàm get/list.
- Không map request trực tiếp vào entity theo cách overwrite field server-managed nếu project tách input/output model.
- Không đưa business rule phức tạp, service call hoặc external call vào mapping profile.

## Data Và Migration

- Không tự tạo migration file và không tự chạy migration command, trừ khi user yêu cầu rõ.
- Nếu thay đổi entity/schema/ORM configuration, ghi migration note trong `docs/Test/` và `docs/report/`.
- Migration note cần nêu schema/config nào đổi, command user cần tự chạy và phần verify phụ thuộc migration.
- Query phải kiểm tra N+1, full table scan, index, include dư, `Select *`, tracking dư, projection, batch update/delete, transaction, deadlock/lock lâu, query lặp và khả năng cache.

## Performance Và Security

Trước khi kết thúc task có ảnh hưởng runtime, kiểm tra:

- Performance: memory, CPU, database, IO, network, serialization, large object, reflection, LINQ nhiều tầng, loop lồng nhau, allocation, string concatenation, async blocking, thread safety.
- Security: SQL injection, XSS, CSRF, authentication, authorization, mass assignment, sensitive data, secret/connection string, permission, input validation, output encoding, rate limit, audit log.

Không log secret/PII và không hardcode credential/config nhạy cảm.

## Tooling Và Patch Safety

- Ưu tiên thay đổi nhỏ, exact scope, kiểm tra diff sau mỗi nhóm patch quan trọng.
- Trên Windows/PowerShell, tránh pipeline/redirect gây sai encoding khi patch file UTF-8; nếu patch tool lỗi encoding/newline, dùng edit script exact-match và verify lại bằng diff/rg.
- Không ghép path thủ công khi dễ tạo path lặp như `<repo>\<repo>`; resolve từ cwd và kiểm tra `Test-Path` trước khi sửa file.
- Khi chèn code vào controller hoặc file có XML doc/attribute, tìm boundary rõ ràng (`}` action trước, summary/action sau) thay vì insert theo keyword mơ hồ.
- Nếu build sinh warning mới ở file vừa sửa, xử lý hoặc ghi rõ lý do; không để warning do chèn sai XML doc/attribute.

## Documentation & Skill Evolution
 
- Public API/public method mới cần summary nếu convention repo yêu cầu hoặc codebase đang dùng XML/docs comment.
- Logic đặc biệt, business rule, regex, magic number hoặc field đặc biệt cần ghi chú ngắn, đúng trọng tâm.
- Không comment thừa hoặc lặp lại điều code đã nói rõ.
- **Quy tắc cập nhật Skill (Skill Evolution Invariants)**:
  - Khi mở rộng hoặc cập nhật các file `skills/*/SKILL.md`, tuyệt đối không cắt xén, nén tắt hoặc làm mất các phần cấu hình, code mẫu nền tảng đã có sẵn.
  - Phải hướng dẫn sâu, thực tế, kèm phân tích cạm bẫy và ví dụ code C# đối chiếu (Bad vs Good). Cho phép độ dài file skill vượt quá 500 dòng khi cần thiết để bảo đảm tính chi tiết, đầy đủ và khả thi cao của nội dung.
  - Tôn trọng phân định trách nhiệm: Phần cú pháp/ORM thuộc về `code-*`, phần quy mô/giải pháp thuộc về `ops-solution-design`, phần phân tán thuộc về `infra-*`. Không chèn ép vượt phạm vi của file.

## Test Và Verify

- Logic nghiệp vụ mới cần unit test focused nếu repo có test pattern phù hợp.
- API/integration/runtime vẫn cần manual verification checklist khi không thể tự động hóa đầy đủ.
- Chạy verify nhỏ nhất liên quan trước; chỉ mở rộng khi cần thêm tự tin.
- Nếu không chạy được test/build, ghi rõ command, lỗi chính và blocker môi trường trong report.

## Fast-Track & Hotfix Mode (`aiagent-fast`)

Khi người dùng yêu cầu xử lý task gấp (hotfix, micro-feature, sửa logic khẩn cấp):
- Kích hoạt qua skill `skills/aiagent-fast/SKILL.md` (Codex: `$aiagent:aiagent-fast`, Claude Code: `/aiagent:aiagent-fast`, Antigravity: `/aiagent-fast` hoặc gọi skill `aiagent-fast`).
- Bỏ qua các bước sinh tài liệu trung gian (`docs/requirements`, `docs/plans`, `docs/Test`).
- Bắt buộc tuân thủ 3 chốt chặn an toàn: (1) Quét blast radius/LSP trước khi sửa; (2) Phẫu thuật mã nguồn chính xác (Surgical Edit); (3) Chạy test/build tại chỗ xác minh trước khi báo cáo kết quả trong chat.

## Artifact Naming

Mọi artifact cùng một chức năng phải dùng chung `artifact-group-slug` ở đầu tên file. Ví dụ `order-create` phải xuất hiện ở đầu BA, brainstorm, requirement, plan, test, new flow và report. Xem `docs/ARTIFACT_NAMING.md`.

## Artifact Output

- BA docs: `docs/ba/` (index: `docs/ba/README.md`, templates: `docs/ba/template-ba-module.md`, `docs/ba/template-ba-split-index.md`).
- Brainstorm: `docs/brainstorms/` (template: `docs/brainstorms/template-brainstorm.md`).
- Requirement: `docs/requirements/`.
- Old flow: `docs/old_flows/`.
- New flow: `docs/new_flows/` (template: `docs/new_flows/template-new-flow.md`).
- Plan/context: `docs/plans/`.
- Test guide: `docs/Test/` (template: `docs/Test/template-test-guide.md`).
- Delivery report: `docs/report/` (template: `docs/report/template-delivery-report.md`).
- Risk/open decision: `docs/risks/`.
## Git

- Không commit, branch, push hoặc mở PR nếu user chưa yêu cầu.
- Không revert thay đổi không do mình tạo.
- Trước report cuối task/phase, lấy trạng thái thay đổi nếu repo có Git.
- Nếu Git bị chặn bởi `dubious ownership`/`safe.directory`, ghi lỗi và command đề xuất trong report; chỉ thay đổi global Git config khi user cho phép.
