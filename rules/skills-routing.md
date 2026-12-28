---
trigger: always_on
description: Index of all available project skills and when to load them
---

# Định Tuyến Skills

Tất cả project skills nằm tại `skills/<skill-name>/SKILL.md`. `skills/` là source of truth duy nhất cho project-level skills; không tạo mirror skill trong `agent/shared` hoặc `.codex`.

Trước khi implement task không-trivial, kiểm tra skill liên quan trong file này và đọc đúng `SKILL.md` trước khi sửa code. Không đọc toàn bộ `skills/` hoặc toàn bộ `docs/` nếu không cần; route theo request type, module, phase hoặc artifact đang xử lý.

## Rule Bắt Buộc

- Chuẩn viết code bắt buộc: Mọi code qua AIAgent phải tuân thủ `skills/code-clean-pragmatic/SKILL.md`. Triệt tiêu try-catch và if-else lồng nhau, ghi chú tiếng Anh <= 4 dòng bảo vệ luồng.
- Quy chuẩn cập nhật Skill (Skill Authoring & Evolution Rules):
  1. **Bảo tồn nội dung nền tảng (Never Drop Baseline Sections)**: Khi cập nhật hoặc mở rộng skill, cấm cắt bỏ, nén tắt hoặc ghi đè làm mất các phần quy chuẩn, mẫu code cấu hình và binding đã có.
  2. **Chi tiết, thực dụng, có code mẫu (Deep, Actionable & Concrete)**: Hướng dẫn kỹ thuật phải có giải thích cơ chế, cạm bẫy thực tế và kèm theo code mẫu tương phản (Bad vs Good). Tuyệt đối không viết sơ sài hoặc lý thuyết chung chung. Cho phép file skill dài trên 500 dòng để bảo đảm tính đầy đủ, rõ ràng và khả thi.
  3. **Phân tách theo trách nhiệm (Single Responsibility per Skill)**:
     - `code-*`: Hướng dẫn cú pháp, cấu hình ORM, repository, pattern code ở mức component.
     - `ops-solution-design`: Thiết kế giải pháp tổng thể, ma trận quy mô (scale thresholds), chia nhỏ phase.
     - `infra-*`: Cơ chế hạ tầng phân tán, background jobs, đồng bộ, cache, outbox.
  4. **Trần `24.000 byte` cho `SKILL.md` & `rules/*.md` (Antigravity Preload Limit)**: Phần thân `SKILL.md` (không tính frontmatter, tính cả CRLF) và mỗi `rules/*.md` nên giữ `<= 21.000 byte` và bắt buộc `<= 24.000 byte`. Khi vượt ngưỡng, tách ví dụ/mục mở rộng sang `references/appendix.md` (hoặc `docs/*_APPENDIX.md`) kèm con trỏ ở mục gốc — cấm cắt bỏ nội dung.
  5. **Chuẩn cấu trúc & Liên kết đồ thị (Contract & Graph Integrity)**: Mọi `SKILL.md` phải có `## Done when:`, `## Next step:`, ví dụ minh họa, đánh số mục không trùng, dùng tên skill đầy đủ prefix (`flow-*`/`ops-*`/`code-*`/`infra-*`), có fallback `Grep` nếu dùng LSP/MCP, không để path chết hoặc tên dự án riêng (`docs/PUBLIC_DATA_POLICY.md`). Khi thêm skill mới hoặc đổi luồng, đồng bộ `FLOW.md`, `WORKFLOW.md`, `rules/skills-routing.md`, `agents/*.md` (+ `adapters/claude/agents/*.md`), `docs/*` templates liên quan, `README.md`, `docs/QUICKSTART_INTEGRATION.md` và chạy `python -m unittest discover -s tests -p "test_*.py"` + `agy plugin validate .`.
- BA docs: khi user cung cấp BA source lớn (> 250 dòng hoặc > 12 KB), bắt buộc shard bằng `skills/flow-requirements-elicitation/scripts/shard_doc.py` (hoặc tách theo `docs/ba/template-ba-module.md` + `docs/ba/template-ba-split-index.md`) và đọc tuần tự đủ `N/N` shards để không sót ý. Khi task cần nghiệp vụ, đọc `docs/ba/README.md` và đúng file BA liên quan trong `docs/ba/` trước khi lập brainstorm hoặc plan.
- Spec / BA–Dev–QC Review: khi user yêu cầu rà soát/bổ sung tài liệu BA hoặc spec theo từng bước, phản biện công thức/thuật toán Big-O bằng ngôn ngữ dễ hiểu, đánh giá hiệu năng `×2/×5/×10`, ảnh hưởng dây chuyền/khóa đồng thời và gắn mục "Vấn đề cần làm rõ và thảo luận" ở cuối mỗi bước, đọc `flow-spec-review` trước khi chuyển sang `ops-solution-design`.

- Discovery/design/review: dùng `ops-project-discovery`, `ops-solution-design`, `ops-code-review-checklist` khi task đủ phức tạp hoặc user yêu cầu rõ.
- Facade/dynamic reuse: khi task chạm `Infrastructure/Facades`, facade, base class, RedisStream, ES, cache, repository, storage hoặc background job, đọc `ops-facade-reuse` trước. Ưu tiên kế thừa hoặc gọi lại hạ tầng có sẵn thay vì tự code lại.
- Message/response/error: khi task chạm controller/API response, service exception, validator `.WithMessage`, business error, success/error message, `Messages<T>`, localization/message key hoặc response wrapper, đọc `ops-message-convention` trước khi code để tránh trả message sai cấu trúc.
- Migration: khi chạm entity/schema/ORM configuration, đọc skill ORM phù hợp; với EF Core đọc `code-ef-core`. Agent không tự tạo migration file và không tự chạy migration command nếu user chưa yêu cầu rõ.
- Dynamic 6-branch routing: tham khảo `FLOW.md` để chọn đúng nhánh làm việc phù hợp.
- Specialized templates: dùng `template-delta-spec.md` cho mở rộng nhỏ, `template-bugfix-rca.md` cho sửa lỗi và `template-review-report.md` cho code review.
- Behavior change: nếu flow thay đổi, đọc `flow-new-flow-output`, `flow-test-guide-output`, `flow-delivery-report` để cập nhật artifact.
- Visual explainer / onboarding: khi user muốn giải trình trực quan, tóm tắt luồng/sự cố RCA/quy tắc nghiệp vụ thành trang HTML tương tác (hoặc slide/story dễ hiểu cho PM, BA, QC, khách hàng, người mới), đọc `flow-onboard`.
- Humanize: nếu user muốn câu trả lời tự nhiên/bớt AI/bớt robotic, đọc `flow-humanizer`, trừ khi output là code hoặc artifact format cứng.

## Mạng Lưới Dẫn Truyền Liên Kết Giữa Các Tầng (The Neural Handoff Matrix)

Mọi thao tác của hệ sinh thái AIAgent kết nối liền mạch như mạng nơ-ron thần kinh theo 4 chặng chuyển giao bất biến:

```text
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ 1. NHẬN DIỆN & ĐẶC TẢ (Discovery & Requirements — Clarification & Ambiguity Synapse)  │
│    ops-project-discovery ──► flow-requirements-elicitation / ba-analyst ◄──► User      │
│                                      │ (Interview-First: ask_question / chat)          │
│                                      ▼                                                 │
│                        flow-spec-review (surface OPEN BLOCKING ──► User)               │
│                                      │ [Mechanical Clarification Gate]                 │
│                                      ▼                                                 │
│                         ops-solution-design ──► plan-agent                             │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
                                            ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ 2. LẬP KẾ HOẠCH & BÓC TÁCH (Breakdown & Planning)                                      │
│    ops-solution-design ──► flow-task-breakdown ──► flow-plan-output ──(Gate Duyệt Plan)
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
                                            ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ 3. THI CÔNG KỸ THUẬT THEO LỚP (Layered Implementation & Invariants)                    │
│    code-module-structure ──► code-ef-core ──► code-repository ──► code-concurrency-patterns
│           ▲                                         ▲
│           │ (Tái sử dụng Facade)                    │ (Atomic CAS / Cache / Queue)
│    ops-facade-reuse                          infra-redis / infra-cache / infra-background-jobs
│           │                                         │
│           ▼                                         ▼
│    code-validations ──► code-automapper ──► code-dependency-injection ──► code-api-design
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
                                            ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ 4. KIỂM THỬ, REVIEW & BÀN GIAO (Verification, Review & Delivery - Neural Mesh)         │
│    aiagent-test-crafting (Gate 1: Pre-Code) ──► code-unit-test ──► aiagent-test-crafting (Gate 2: Pre-QC)
│         ▲                     │                                       │            │   ▲
│         │ (PoC Failing Test)   ▼                                       ▼            ▼   │ (Feedback Loop)
│         │           ops-code-review-checklist                    flow-new-flow  flow-test-guide (Khóa cơ học)
│         └─────────────────────────────────────────────────────────────── aiagent-review ───► delivery-report
└────────────────────────────────────────────────────────────────────────────────────────┘
```

1. **Từ Khảo sát sang Kế hoạch (Clarification & Ambiguity Synapse $\rightarrow$ Plan)**:
   - `ops-project-discovery` khảo sát kiến trúc (nạp `.aiagent/custom/` nếu có) $\rightarrow$ `flow-requirements-elicitation` / `ba-analyst` ở **Interview-First Mode** (shard nếu BA doc > 250 dòng/12KB; Turn 1 hỏi 3–5 câu ưu tiên qua `ask_question`/chat, cấm ghi file ngay trừ khi bypass). Với **Nhánh 2 (Delta)**: sau `Blast Radius Scan`, chạy **Ambiguity Check / Clarification** qua `ask_question`/chat nếu edge case, validation rule hoặc business impact còn mờ trước khi chốt `Delta Spec` / `Mini Plan`.
   - `flow-requirements-elicitation` chốt 7 dimensions $\rightarrow$ `flow-spec-review` (Bước 0: **Goal Alignment** đối chiếu `Goal`/`Done means` với prompt gốc, dừng/đề xuất tách phiên hoặc worktree nếu phát hiện Goal Drift; sau đó thẩm định 5 trục và **surface `OPEN (BLOCKING)` cho user**, cấm tự `RESOLVED` hoặc hạ `NON-BLOCKING`) $\rightarrow$ **Mechanical Clarification Gate** (kiểm per-phase `Clarification Rounds >= 1` hoặc `Bypassed by user`, không còn `Has OPEN (BLOCKING)`) $\rightarrow$ `ops-solution-design` $\rightarrow$ `plan-agent` (`flow-task-breakdown` + `flow-plan-output`, kiểm Goal Alignment trước khi ghi plan).
2. **Từ Kế hoạch sang Thi công (Plan $\rightarrow$ Code Layers)**:
   - Phase 1 (Schema & DB): `code-module-structure` $\rightarrow$ `code-ef-core` $\rightarrow$ `code-repository`.
   - Phase 2 (Hạ tầng & Đồng thời): `ops-facade-reuse` kết nối với `code-concurrency-patterns`, `infra-redis`, `infra-cache`, `infra-background-jobs`.
   - Phase 3 (Logic & Mapping): `code-validations` $\rightarrow$ `code-automapper` $\rightarrow$ `code-dependency-injection`.
   - Phase 4 (Cửa ngõ API): `code-api-design` phối hợp với `ops-message-convention` để đảm bảo API contract và mã lỗi chuẩn xác.
3. **Từ Thi công sang Nghiệm thu (Autonomous Neural Mesh: Code $\rightarrow$ Test $\rightarrow$ Report)**:
   - Trước khi sửa code: `aiagent-test-crafting` (Gate 1) kích hoạt **Adaptive Latency Reflex**:
     - *Full-Scan Mode (Nhánh 1, 2, 4)*: Quét blast radius qua LSP và rào 6 chiều nghiệp vụ (Ambiguity Gate đồng bộ Clarification Synapse qua `ask_question`/chat) $\rightarrow$ `code-unit-test` viết test focused theo ma trận.
     - *Rapid-Synapse Mode (Fast-Track/Hotfix)*: Quét nhanh callers (≤ 30s) + viết 1 test tái hiện lỗi (Red), zero-doc footprint.
   - Sau khi code xong: `aiagent-test-crafting` (Gate 2) chạy lệnh build/test thực tế (Unit/Domain qua `code-unit-test` và Live E2E qua `infra-e2e-verification` khi đụng Worker/Stream/DB thật) và đính kèm tóm tắt log pass (tên lệnh, số case pass/fail, exit code; hoặc lý do chặn + lệnh build/smoke check nếu thiếu test runner/chặn môi trường) $\rightarrow$ **Mechanical Enforcement Gate** khóa cứng `flow-test-guide-output` / `flow-delivery-report` (cấm báo xong suông).
   - **Bidirectional Feedback Loop**: `aiagent-review` (gồm cả `Claims Check` & `Deletion Check`) khi phát hiện defect Critical/High lập tức kích hoạt `aiagent-test-crafting` sinh testcase phản chứng thực tế $\rightarrow$ `flow-delivery-report` xuất bản kết quả + ghi nhận `Retrospective / Pitfall` nếu kết thúc epic/bug khó.

## Danh Sách Skills

### Workflow Entrypoints & Setup

- `skills/aiagent-fast/SKILL.md` — Quy trình Fast-Track (Code Nhanh) giải quyết task khẩn cấp, hotfix, micro-feature, rút gọn flow và zero-doc footprint.
- `skills/aiagent-flow/SKILL.md` — Định tuyến và thực thi yêu cầu theo cây quyết định động 6 nhánh trong `FLOW.md`.
- `skills/aiagent-review/SKILL.md` — Khởi chạy rà soát chất lượng mã nguồn 5 chiều ở chế độ Read-Only an toàn.
- `skills/aiagent-setup/SKILL.md` — Khởi tạo nhanh cấu hình Project Binding và cấp quyền chạy cho AIAgent.
- `skills/aiagent-test-crafting/SKILL.md` — Nhạc trưởng thiết kế kiểm thử 2 cổng (Gate 1 Pre-Code & Gate 2 Pre-QC) và bộ lọc bắt bệnh nghiệp vụ 6 chiều.

### Operating Procedure



- `skills/ops-project-discovery/SKILL.md` — Đọc/tóm tắt rule, convention, architecture, existing pattern trước khi code; xử lý rule conflict.
- `skills/ops-facade-reuse/SKILL.md` — Discovery và reuse `Infrastructure/Facades`/shared infrastructure dynamic: base class, wrapper, extension, RedisStream, ES, repository, cache, file storage, background jobs.
- `skills/ops-message-convention/SKILL.md` — Quy ước message/response/error cho API, service exception, validator, `Messages<T>`, success/error wrapper; tránh hard-code/trả message sai cấu trúc.
- `skills/ops-solution-design/SKILL.md` — Phân tích impact, chọn design/pattern, trade-off, reuse strategy và task breakdown trước implement.
- `skills/ops-code-review-checklist/SKILL.md` — Review code theo requirement, convention, architecture, DB, performance, security, tests, docs, migration.

### Coding Techniques

- `skills/code-clean-pragmatic/SKILL.md` — Tiêu chuẩn viết code thực dụng, trong sáng, dễ đọc và dễ review; dẹp bỏ try-catch và if-else lồng nhau, comment tiếng Anh <= 4 dòng.
- `skills/code-api-design/SKILL.md` — Controller/API design, route, request binding, response wrapper, permission.
- `skills/code-module-structure/SKILL.md` — Cấu trúc module/thư mục/file theo bounded context và layer hiện có.
- `skills/code-dependency-injection/SKILL.md` — Service & DI pattern, constructor injection, lifetimes, scanning, decorator, scope management.
- `skills/code-repository/SKILL.md` — Repository pattern & Unit of Work khi service truy cập database.
- `skills/code-ef-core/SKILL.md` — EF Core entity/config/relationship/query/migration rules.
- `skills/code-validations/SKILL.md` — Input/business validation, uniqueness, race condition, DB constraint boundary.
- `skills/code-concurrency-patterns/SKILL.md` — Xử lý đồng thời cao, Atomic CAS SQL, In-Memory Queue và Local Admission Queue trước RedLock.
- `skills/code-automapper/SKILL.md` — AutoMapper profile + Response/DTO mapping; dùng `ProjectTo<TResponse>` cho list/search/query nếu đó là convention repo.
- `skills/code-unit-test/SKILL.md` — Unit test cho service/policy/business rule, idempotency, validation, state transition, query/filter.

### Infrastructure

- `skills/infra-background-jobs/SKILL.md` — Background jobs/workers, retry, idempotency, scope management, recurring jobs.
- `skills/infra-cache/SKILL.md` — Cache strategy, cache-aside, TTL, invalidation, cache key design.
- `skills/infra-redis/SKILL.md` — Redis key design, TTL, lock, counter, pub/sub, cache-vs-state trade-off.
- `skills/infra-distributed-sync/SKILL.md` — Đồng bộ dữ liệu đa cụm, Outbox batching/deduplication, bảo toàn audit snapshot và idempotency.
- `skills/infra-elasticsearch/SKILL.md` — Search/index design, alias, bulk indexing, DB sync boundary.
- `skills/infra-file-storage/SKILL.md` — Object/file storage, upload/download/delete, pre-signed URL, multipart, metadata consistency.
- `skills/infra-logging/SKILL.md` — Structured logging, levels, correlation, sensitive data hygiene.
- `skills/infra-mqtt/SKILL.md` — MQTT wrapper/subscriber, topic routing, QoS, reconnect.
- `skills/infra-dotnet-build-recovery/SKILL.md` — Xử lý `dotnet build/test` lỗi lock `bin/obj`, MSBuild server, compiler server, generated files.
- `skills/infra-e2e-verification/SKILL.md` — Kiểm thử E2E thực chiến trên DB clone, Redis Streams, Workers, Brokers cô lập bằng env vars, đối chiếu 3-Way Truth Check và cleanup hậu kiểm.

### Requirements, Plans, Artifacts

- `skills/flow-requirements-elicitation/SKILL.md` — Làm rõ requirement kiểu BA trước khi planning feature.
- `skills/flow-requirements-output/SKILL.md` — Ghi requirement vào `docs/requirements/<artifact-group-slug>-requirement.md`.
- `skills/flow-spec-review/SKILL.md` — Thẩm định & phản biện đặc tả liên ngành BA–Dev–QC theo 5 trục (ISO 29148, Decision Table, Big-O số học, Scale/Incremental CRUD, SFMEA/Lock Contention) và đặt mục "Vấn đề cần làm rõ và thảo luận" cuối từng bước.
- `skills/flow-task-breakdown/SKILL.md` — Chia requirement thành phase/task buildable.
- `skills/flow-plan-output/SKILL.md` — Ghi plan vào `docs/plans/<artifact-group-slug>-plan.md`.
- `skills/flow-old-flow-analysis/SKILL.md` — Trace legacy/existing flow, call chain, DB/Redis read-write points, response/finalize.
- `skills/flow-new-flow-output/SKILL.md` — Chuẩn hóa `docs/new_flows` sau implement hoặc behavior change; bắt buộc dùng `docs/new_flows/template-new-flow.md`.
- `skills/flow-test-guide-output/SKILL.md` — Chuẩn hóa `docs/Test`, manual verification, seed/mock/stub, expected result, evidence; bắt buộc dùng `docs/Test/template-test-guide.md`.
- `skills/flow-delivery-report/SKILL.md` — Chuẩn hóa `docs/report`, đã làm/chưa làm/build-test/git status/blocker; bắt buộc dùng `docs/report/template-delivery-report.md`.
- `skills/flow-risk/SKILL.md` — Ghi risk/open decision vào `docs/risks` khi user yêu cầu theo dõi.
- `skills/flow-humanizer/SKILL.md` — Rewrite prose tự nhiên hơn, không dùng cho code hoặc artifact format cứng.
- `skills/flow-onboard/SKILL.md` — Dựng trang giải trình / onboard tương tác một file HTML (đa ngữ VI/EN/JA, dark mode, 15 visual patterns) kèm báo lại nguồn/giả định.
- `skills/flow-skill-creator/SKILL.md` — Tạo/cập nhật skill mới khi user muốn mở rộng capability của AIAgent.
