# AIAgent - Bộ Kỹ Năng Kỹ Thuật & Workflow Đa Nền Tảng

AIAgent là bộ giải pháp toàn diện bao gồm kỹ năng kỹ thuật, quy tắc kiến trúc, agent chuyên trách và công cụ phân phối luồng công việc cho **Codex**, **Claude Code** và **Antigravity**. Cả ba nền tảng cùng nạp chung một lõi tri thức tại `skills/`, `rules/` và `agents/`; các adapter của từng nền tảng chỉ đóng vai trò khai báo giao tiếp mỏng.

---

## 1. Giới Thiệu Tổng Quan

AIAgent được thiết kế nhằm chuẩn hóa quy trình kỹ nghệ phần mềm chuyên nghiệp cho hệ sinh thái .NET và hệ thống phân tán. Hệ thống tập trung vào tính thực chiến, khả năng chống lỗi cao và tối ưu hóa chi phí token.

Hệ thống hoạt động độc lập với TDQ Workflow. TDQ có thể được cài đặt song hành như một công cụ hỗ trợ quy trình nếu cần.

---

## 2. Hệ Thống Có Gì? (Thành Phần Cốt Lõi)

Kho tài nguyên của AIAgent được cấu trúc thành các khối module độc lập và di động:

- **43 Kỹ Năng Kỹ Thuật (`skills/`)**:
  - *Workflow Entrypoints & Setup (5)*: Lập trình khẩn cấp (`aiagent-fast`), điều phối toàn trình (`aiagent-flow`), rà soát 5 chiều (`aiagent-review`), cấu hình dự án (`aiagent-setup`), thiết kế kiểm thử 2 cổng (`aiagent-test-crafting`).
  - *Operating Procedure (5)*: Khảo sát dự án (`ops-project-discovery`), tái sử dụng hạ tầng (`ops-facade-reuse`), thiết kế giải pháp (`ops-solution-design`), quy ước thông điệp (`ops-message-convention`), checklist kiểm duyệt (`ops-code-review-checklist`).
  - *Coding Techniques (10)*: Chuẩn viết code (`code-clean-pragmatic`), API (`code-api-design`), cấu trúc module (`code-module-structure`), DI (`code-dependency-injection`), Repository & UnitOfWork (`code-repository`), EF Core (`code-ef-core`), Validation (`code-validations`), Concurrency (`code-concurrency-patterns`), AutoMapper (`code-automapper`), Unit Test (`code-unit-test`).
  - *Infrastructure & Multi-Node (10)*: Background Jobs (`infra-background-jobs`), Caching (`infra-cache`), Redis (`infra-redis`), đồng bộ đa cụm (`infra-distributed-sync`), Elasticsearch (`infra-elasticsearch`), File Storage (`infra-file-storage`), Logging (`infra-logging`), MQTT (`infra-mqtt`), phục hồi build (`infra-dotnet-build-recovery`), kiểm thử E2E hạ tầng thật (`infra-e2e-verification`).
  - *Flow & Artifacts (13)*: Thu thập yêu cầu, thẩm định đặc tả liên ngành BA–Dev–QC (`flow-spec-review`), phân rã task, phân tích luồng cũ, xuất đặc tả, kế hoạch, hướng dẫn kiểm thử, báo cáo bàn giao và dựng trang giải trình/onboard trực quan (`flow-onboard`).
- **5 Agent Chuyên Trách (`agents/`)**:
  - `orchestrator-agent`: Điều phối và định tuyến tổng thể workflow (`new-feature`, `continuation`, `spec-review`, `old-flow`) kèm **Mechanical Clarification Gate** (`Clarification Rounds` & `Spec Review`).
  - `ba-analyst`: Vận hành ở **Interview-First Mode** — thu thập, chất vấn đủ **7 dimensions** (Turn 1 trả về 3–5 câu hỏi ưu tiên qua `ask_question`/chat, cấm ghi file ngay trừ khi user bypass) và bàn giao sang `flow-spec-review` khi có công thức/tài nguyên dùng chung.
  - `plan-agent`: Kiểm **Mechanical Clarification Gate** (`Clarification Rounds >= 1` hoặc `Bypassed by user`) và **Spec Review Gate** (`OPEN (BLOCKING)`), thiết kế giải pháp kiến trúc, lập kế hoạch theo phase kèm `## Pre-Implementation Gate`.
  - `implement-agent`: Kiểm `Pre-Implementation Gate`, nạp Dual-Gate (`aiagent-test-crafting`), `ops-facade-reuse`, `ops-message-convention` và viết mã nguồn kèm unit test.
  - `old-flow-analyst`: Dò vết chuỗi gọi hàm và phân tích luồng thực thi kế thừa.
- **5 Lệnh Slash Command Trực Tiếp (`commands/`)**:
  - `/aiagent:aiagent-fast` (hoặc `/aiagent-fast`): Quy trình Fast-Track giải quyết task khẩn cấp, hotfix, micro-feature với zero-doc footprint.
  - `/aiagent:aiagent-flow` (hoặc `/aiagent-flow`): Kích hoạt định tuyến theo cây quyết định động 6 nhánh.
  - `/aiagent:aiagent-test-crafting` (hoặc `/aiagent-test-crafting`): Nhạc trưởng thiết kế kiểm thử 2 cổng và săn lỗi nghiệp vụ.
  - `/aiagent:aiagent-review` (hoặc `/aiagent-review`): Khởi chạy review code 5 chiều ở chế độ Read-Only.
  - `/aiagent:aiagent-setup` (hoặc `/aiagent-setup`): Hướng dẫn kiểm tra và cấu hình nhanh Project Binding cho dự án hiện tại.
- **Quy Chuẩn Kiến Trúc & Định Tuyến (`rules/`)**:
  - `rules/AGENTS.md`: Luật nền luôn bật khi nạp plugin trên Antigravity (6-branch routing, safe reuse, dual-gate verification).
  - `rules/architecture.md`: Khung kiến trúc phân tầng kèm Project Binding Section (các mục mở rộng tách sang `docs/ARCHITECTURE_APPENDIX.md`, giữ kích thước nạp dưới 24.000 byte).
  - `rules/coding_conventions.md`: Quy chuẩn đặt tên, xử lý bất đồng bộ và an toàn bộ nhớ.
  - `rules/skills-routing.md`: Bảng chỉ mục nạp kỹ năng tiết kiệm token (tối ưu phần thân `SKILL.md` dưới 24.000 byte; các phụ lục mở rộng đặt tại `references/appendix.md`).

---

## 3. Sơ Đồ Luồng Hoạt Động (System Flow)

### 3.0. Sơ Đồ Tổng Thể Luồng Vận Hành & Ánh Xạ Thành Phần Plugin

Sơ đồ dưới đây mô tả toàn bộ vòng đời xử lý một yêu cầu từ lúc tiếp nhận đến khi bàn giao, cùng bảng ánh xạ từng khối sang đúng thành phần bên trong plugin `AIAgent`:

```mermaid
flowchart TD
    U["Người dùng gửi yêu cầu"] --> R0["Tầng Luật Nền Luôn Bật (Quy tắc cốt lõi và Chỉ mục kỹ năng)"]
    R0 --> RT["Bộ Định Tuyến Trung Tâm (Phân loại 6 nhánh, Làn khẩn cấp và Tiện ích)"]

    RT -.->|"Cần công cụ hỗ trợ nhanh"| UTIL["Nhóm Tiện Ích Độc Lập (Cài dự án, Trang giải trình HTML, Làm tự nhiên lời văn, Tạo skill mới)"]

    RT -->|"Lỗi gấp production hoặc sửa nhỏ 1-3 file"| FAST["Làn Khẩn Cấp (Sửa nhanh không sinh tài liệu trung gian)"]
    FAST -->|"Quét nhanh callers dưới 30 giây và 1 test đỏ"| G1

    RT -->|"Nhánh 1: Tính năng mới"| B1_BA["Bước 1A: Làm rõ nghiệp vụ theo vai trò BA"]
    RT -->|"Nhánh 2: Mở rộng nhỏ"| B2["Quét vùng ảnh hưởng và Đặc tả phần thay đổi"]
    RT -->|"Nhánh 3: Sửa lỗi"| B3["Tái hiện lỗi bằng test đỏ và Tìm nguyên nhân gốc"]
    RT -->|"Nhánh 4: Tái cấu trúc code"| B4["Bọc lưới an toàn bằng Unit Test rồi tách bước nhỏ"]
    RT -->|"Nhánh 5: Review PR hoặc Diff"| REV["Rà soát 5 chiều Chỉ-Đọc (Kiến trúc, Hiệu năng, Bảo mật, Luồng, Cú pháp)"]
    RT -->|"Nhánh 6: Khảo sát hoặc Tư vấn"| B6["Khảo sát dự án, Dò vết luồng cũ và Tư vấn kiến trúc trong chat"]

    B1_BA["Bước 1A: Làm rõ nghiệp vụ Interview-First (BA)"] <-->|"Turn 1 hỏi 3-5 câu ưu tiên qua ask_question hoặc chat"| U
    B1_BA -->|"Ghi đặc tả kèm Clarification Rounds và Spec Review"| REQ["Tài liệu Đặc tả Yêu cầu"]
    REQ -->|"Nghiệp vụ có công thức, tải lớn hoặc tài nguyên dùng chung"| SR["Bước 1B: Thẩm định đặc tả liên ngành BA - Dev - QC (5 trục)"]
    SR -->|"Surface OPEN BLOCKING trực tiếp lên chat hoặc ask_question"| STOP1["DỪNG: Chốt ngay câu hỏi mở với người dùng, cấm suy diễn"]
    SR -->|"Đạt Mechanical Clarification Gate (Clarification Rounds và Resolved)"| DESIGN["Thiết kế giải pháp và Chuẩn hóa CSDL nền"]
    REQ -->|"Đạt Mechanical Clarification Gate (Nghiệp vụ đơn giản)"| DESIGN
    DESIGN --> PLAN["Lập kế hoạch theo từng giai đoạn (Kèm Cổng Tiền Thi Công)"]
    PLAN -->|"Người dùng rà soát, ghi chú và tick duyệt"| GATE_P["Cổng Tiền Thi Công (Bắt buộc đủ dấu duyệt)"]

    GATE_P --> G1["Cổng Kiểm Thử 1: Trước khi viết code (Quét ảnh hưởng, 6 chiều lỗi, Chốt điểm mờ)"]
    B2 --> G1
    B3 --> G1
    B4 --> G1

    G1 --> IMPL["Thi công mã nguồn theo từng lớp (Code sạch, Kiểm tra trước khi tái sử dụng, Chuẩn thông điệp và Hạ tầng)"]
    IMPL --> G2["Cổng Kiểm Thử 2: Trước khi giao QC (Chạy test thật, Kiểm chứng trạng thái CSDL và E2E)"]

    G2 -->|"Bàn giao đầy đủ cho Nhánh 1, 2, 4"| DOCS["Bộ Hồ Sơ Bàn Giao (Luồng mới, Hướng dẫn kiểm thử, Báo cáo nghiệm thu, Ghi nhận rủi ro)"]
    G2 -->|"Vá gọn cho Làn khẩn cấp hoặc Nhánh 3"| CHAT["Báo cáo trực tiếp trong chat (Không sinh tài liệu thừa)"]
    G2 -->|"Tự kiểm duyệt trước khi chốt"| REV

    B6 -->|"Có yêu cầu soát lỗi hoặc đánh giá rủi ro"| REV
    REV -->|"Phát hiện lỗi Nghiêm trọng hoặc Cao"| POC["Chạy bài test phản chứng thực tế trong môi trường cô lập"]
    POC -->|"Xác nhận lỗi thật hoặc hạ mức nếu không tái hiện"| REV
```

#### Chú thích ánh xạ từng khối trên sơ đồ sang thành phần của plugin:

| Khối trên sơ đồ | Thành phần trong plugin `AIAgent` | Vai trò cụ thể |
| :--- | :--- | :--- |
| **Tầng Luật Nền Luôn Bật** | `rules/AGENTS.md`, `rules/skills-routing.md`, `CODEX.md` | Nạp ngay từ đầu; áp đặt quy tắc 6 nhánh, kiểm tra trước khi tái sử dụng, cấm tự chạy migration/commit và chỉ mục 43 skills |
| **Bộ Định Tuyến Trung Tâm** | `FLOW.md`, `WORKFLOW.md`, `aiagent-flow` (skill + command), `agents/orchestrator-agent.md` | Phân loại yêu cầu vào 6 nhánh, Làn khẩn cấp hoặc Tiện ích; điều phối `ba → spec-review → plan → implement` |
| **Nhóm Tiện Ích Độc Lập** | `aiagent-setup`, `flow-onboard`, `flow-humanizer`, `flow-skill-creator` | Gọi trực tiếp theo nhu cầu: cấu hình dự án, tạo trang giải trình HTML đa ngữ, chỉnh văn phong tự nhiên, hoặc tạo skill mới |
| **Làn Khẩn Cấp** | `aiagent-fast` (skill + command) | Vá nhanh hotfix trên 1–3 file; kích hoạt Rapid-Synapse (≤ 30 giây + 1 test đỏ), không sinh file tài liệu trung gian |
| **Bước 1A: Làm rõ nghiệp vụ (BA)** | `agents/ba-analyst.md`, `flow-requirements-elicitation`, `flow-requirements-output` | Vận hành ở **Interview-First Mode** (7 dimensions / 5 tầng); Turn 1 trả về 3–5 câu hỏi ưu tiên qua `ask_question`/chat (cấm ghi file ngay trừ khi bypass), xuất `docs/requirements/` kèm `Clarification Rounds` và `Spec Review: Not reviewed` |
| **Bước 1B: Thẩm định đặc tả 5 trục** | `skills/flow-spec-review/` (main assistant nạp trực tiếp) | Phản biện BA–Dev–QC: ISO 29148/Decision Table, Big-O quy đổi chi phí số, Incremental CRUD, FMEA/Lock Ordering; chèn *"Vấn đề cần làm rõ và thảo luận"* cuối từng bước và **surface trực tiếp `OPEN (BLOCKING)` lên chat / `ask_question`** |
| **Thiết kế giải pháp & Lập kế hoạch** | `agents/plan-agent.md`, `ops-solution-design`, `code-ef-core`, `code-repository`, `flow-task-breakdown`, `flow-plan-output` | Kiểm **Mechanical Clarification Gate** (chặn nếu `Clarification Rounds: 0` không bypass hoặc còn `OPEN (BLOCKING)`), thiết kế DB Baseline, chia phase vào `docs/plans/` kèm `## Pre-Implementation Gate` |
| **Cổng Kiểm Thử 1 & 2 (Dual-Gate)** | `aiagent-test-crafting`, `code-unit-test`, `infra-e2e-verification` | **Gate 1**: quét callers bằng LSP (hoặc fallback `Grep`), rào 6 chiều nghiệp vụ trước code. **Gate 2**: kiểm chứng DB/Outbox/E2E thật trước khi giao QC |
| **Thi công mã nguồn theo từng lớp** | `agents/implement-agent.md`, `ops-project-discovery`, `ops-facade-reuse`, `ops-message-convention`, nhóm 10 `code-*`, nhóm 10 `infra-*`, `rules/architecture.md`, `rules/coding_conventions.md` | Kiểm đủ `Pre-Implementation Gate`, đọc thân hàm trước khi tái sử dụng (báo bug ẩn nếu thấy), viết code sạch theo đúng layer |
| **Rà soát 5 chiều & Phản chứng PoC** | `aiagent-review` (skill + command), `ops-code-review-checklist`, vòng lặp ngược sang `aiagent-test-crafting` | Review chỉ-đọc 5 chiều xếp hạng `Critical → Low`; mọi phát hiện `High/Critical` buộc chạy test PoC cô lập trên code thật rồi dọn sạch |
| **Khảo sát & Dò vết luồng cũ** | `agents/old-flow-analyst.md`, `flow-old-flow-analysis`, `ops-project-discovery` | Lần call chain theo code production thật (DB/Redis/Worker/API), phục vụ Nhánh 2 và Nhánh 6 |
| **Bộ Hồ Sơ Bàn Giao** | `flow-new-flow-output`, `flow-test-guide-output`, `flow-delivery-report`, `flow-risk` | Xuất chuẩn hóa sang `docs/new_flows/`, `docs/Test/`, `docs/report/` và `docs/risks/` |

---

### 3.1. Cây Quyết Định Động 6 Nhánh (Dynamic Routing Tree)

Hệ thống từ bỏ quy trình thác nước cồng kềnh để vận hành linh hoạt theo bản chất yêu cầu:

```text
                           ┌──────────────────────────────────────────────┐
                           │          BƯỚC 0: INTAKE & ROUTING            │
                           │   Phân loại chính xác bản chất yêu cầu       │
                           └──────────────────────┬───────────────────────┘
                                                  │
         ┌──────────────────┬─────────────────────┼─────────────────────┬──────────────────┐
         │                  │                     │                     │                  │
    ┌────▼─────────────┐ ┌──▼───────────────┐ ┌───▼───────────────┐ ┌───▼──────────────┐ ┌─▼────────────────┐
    │     NHÁNH 1      │ │     NHÁNH 2      │ │     NHÁNH 3       │ │     NHÁNH 4      │ │  NHÁNH 5 & 6       │
    │  TÍNH NĂNG MỚI   │ │ MỞ RỘNG (DELTA)  │ │ SỬA LỖI (BUGFIX)  │ │ REFACTOR & CLEAN │ │ REVIEW & KHẢO SÁT  │
    └────┬─────────────┘ └──┬───────────────┘ └───┬───────────────┘ └───┬──────────────┘ └─┬──────────────────┘
         │                  │                     │                     │                  │
         ▼                  ▼                     ▼                     ▼                  ▼
    • Elicitation BA   • Blast Radius Scan   • Repro Failing Test  • Safety Net Tests  • Read-Only Audit
    • Spec Review+ADR  • Delta Spec (Đổi)    • Root Cause (RCA)    • Invariant Protect • 5-Dimension Check
    • Full Spec & Plan • Mini Plan (1-2)     • Surgical Fix        • Step Refactoring  • Severity Ranking
    • Gate Review      • Implement & Test    • Zero Regression     • Report Cấu Trúc   • RCA / Feasibility
    • Code & Delivery  • Sync Delivery Doc   • 3-line RCA Note     • Clean Architecture• (Không sinh doc ảo)
```

### 3.2. Mạng Lưới Dẫn Truyền Thần Kinh Hệ Thống (Autonomous Neural Mesh Architecture)

Toàn bộ 43 kỹ năng và 5 entrypoint slash commands được liên kết thành một **Mạng Lưới Thần Kinh Tự Trị (Autonomous Neural Mesh)**. Luồng thông tin và bằng chứng kỹ thuật được dẫn truyền liên tục qua các khớp thần kinh (Synaptic Signals). Nhờ đó, hệ thống vận hành tự động mà không cần can thiệp thủ công:

```text
                                  ┌──────────────────────────────────────────────────────────┐
                                  │          CENTRAL NERVOUS SYSTEM (aiagent-flow)           │
                                  │        Định tuyến 6 nhánh & Lập bản đồ tri thức          │
                                  └────────────────────────────┬─────────────────────────────┘
                                                               │
                                   [Clarification & Ambiguity Synapse: Interview-First Mode]
                                                               │
                                                               ▼
            ┌────────────────────────────────────────────────────────────────────────────────────────┐
            │ STAGE 1: DISCOVERY & REQUIREMENTS (Clarification & Ambiguity Synapse)                  │
            │  flow-requirements-elicitation / ba-analyst ◄──► User (ask_question / chat)            │
            │                 │ (Turn 1 hỏi 3-5 câu ưu tiên; cấm ghi file khi chưa làm rõ/bypass)    │
            │                 ▼                                                                      │
            │  flow-spec-review (surface OPEN (BLOCKING) trực tiếp lên chat / ask_question)          │
            │                 │                                                                      │
            │                 ▼ [Mechanical Clarification Gate]                                        │
            │    (Clarification Rounds >= 1 | Bypassed by user  &&  Spec Review != Has OPEN BLOCKING)│
            │                 │                                                                      │
            │                 ▼                                                                      │
            │        ops-solution-design ──► plan-agent ──► (Gate Duyệt Plan)                        │
            └──────────────────────────────────────────────────┬─────────────────────────────────────┘
                                                               │
                                   [Synaptic Signal Handoff: Shift-Left Invariant Probing]
                                                               │
                                                               ▼
                                  ┌──────────────────────────────────────────────────────────┐
                                  │      CỔNG ĐẦU: aiagent-test-crafting (Gate 1)            │
                                  │      - Quét LSP Callers & Cross-Impact Matrix            │
                                  │      - Bộ Lọc Bắt Bệnh Nghiệp Vụ 6 Chiều                 │
                                  │      - Ambiguity Gate (đồng bộ Clarification Synapse)    │
                                  └────────────────────────────┬─────────────────────────────┘
                                                               │
                                     ┌─────────────────────────┴─────────────────────────┐
                                     │                                                   │
                 [Rapid-Synapse Mode: Latency ≤ 30s]                [Full-Scan Mode: Deep Probing]
                                     │                                                   │
                                     ▼                                                   ▼
                    ┌─────────────────────────────────┐                 ┌─────────────────────────────────┐
                    │   LÀN KHẨN CẤP (Fast-Track)     │                 │     LÀN TIÊU CHUẨN (Nhánh 1-4)  │
                    │   - 1 Failing Repro Test        │                 │     - Pre-Code Test Case Matrix │
                    │   - Surgical Patch (Zero-Doc)   │                 │     - code-unit-test thi công   │
                    │   - Micro-Gate Verification     │                 │     - Domain Layer Invariants   │
                    └────────────────┬────────────────┘                 └────────────────┬────────────────┘
                                     │                                                   │
                                     └─────────────────────────┬─────────────────────────┘
                                                               │
                                         [Synaptic Signal Handoff: Pre-QC Verification]
                                                               │
                                                               ▼
                                  ┌──────────────────────────────────────────────────────────┐
                                  │      CỔNG CUỐI: aiagent-test-crafting (Gate 2)           │
                                  │      - Black-Box State Mutation Assertion                │
                                  │      - Database / Outbox Event Verification              │
                                  │      - Idempotency & Fault Injection Resilience          │
                                  └───────────┬───────────────────────────────────▲──────────┘
                                              │                                   │
            [Mechanical Black-Box Enforcement]│                                   │ [Bidirectional Feedback Loop:
                                              ▼                                   │  PoC Failing Test Validation]
                           ┌───────────────────────────────────┐                  │
                           │     flow-test-guide-output        │                  │
                           │     - Biên bản nghiệm thu QC      │                  │
                           │     - Payload thực chứng & State  │                  │
                           └──────────────────┬────────────────┘                  │
                                              │                                   │
                                              ▼                                   │
                           ┌───────────────────────────────────┐                  │
                           │       aiagent-review              ├──────────────────┘
                           │       - Rà soát 5 chiều Read-Only │
                           │       - Critical Defect Signals   │
                           └───────────────────────────────────┘
```

#### Các Đặc Tính Kỹ Thuật Chuyên Sâu Của Mạng Lưới (Mesh Architecture Invariants):
1. **Clarification & Ambiguity Synapse & Mechanical Clarification Gate (Interview-First Mode)**:
   Full Execution Autonomy chỉ kích hoạt SAU KHI Spec/Plan được duyệt (Implement/Test/Fix). Tại Stage 1, `flow-requirements-elicitation` / `ba-analyst` buộc vận hành ở **Interview-First Mode** (Turn 1 trả về 3–5 câu hỏi ưu tiên qua `ask_question`/chat thay vì tự ghi file), `flow-spec-review` **surface trực tiếp** các mục `OPEN (BLOCKING)` cho user, và `orchestrator-agent` / `plan-agent` khóa cứng cổng lên plan nếu `Clarification Rounds: 0` (không bypass) hoặc còn `Has OPEN (BLOCKING)`.
2. **Shift-Left Invariant Probing (Thăm Dò Bất Biến Nghiệp Vụ Cổng Đầu)**:  
   Trước khi viết mã, `aiagent-test-crafting` (Gate 1) phân tích đồ thị phụ thuộc qua LSP. Hệ thống kích hoạt **Bộ Lọc Nghiệp Vụ 6 Chiều** (Invariants, State, IDOR, Limits, Saga, Ambiguity) với **Ambiguity Gate** đồng bộ cùng Clarification & Ambiguity Synapse — dừng lại và surface câu hỏi trực tiếp tới user qua `ask_question` / chat thay vì phán đoán cảm tính.
3. **Adaptive Latency Reflex / Tiered Throttle Gate (Phản Xạ Thích Ứng Phân Tầng)**:  
   - *Full-Scan Mode (Deep Probing):* Dành cho Feature mới và Refactor lớn. Triển khai đầy đủ phân tích biên (BVA), heuristic SFDIPOT và ma trận ca kiểm thử toàn diện.
   - *Rapid-Synapse Mode (Micro-Gate):* Dành riêng cho Hotfix và Fast-Track (P0/P1 production). Hệ thống quét nhanh LSP Callers (≤ 30s) và viết 1 repro test (Red $\rightarrow$ Green). Cơ chế zero-doc footprint giúp loại bỏ hoàn toàn độ trễ quy trình khẩn cấp.
4. **Mechanical Black-Box Enforcement Gate (Khóa Ràng Buộc Hộp Đen Cơ Học)**:  
   Khớp nối giữa Gate 2 và `flow-test-guide-output` là khóa cơ học một chiều. Hệ thống phân tách Gate 2 thành **Cấp 1 (Unit/Domain qua `code-unit-test`)** và **Cấp 2 (Live E2E qua `infra-e2e-verification` trên DB/Redis Stream/Worker/Broker cô lập bằng env vars với đối chiếu 3-Way Truth Check)**; chặn xuất bản biên bản bàn giao QC nếu thiếu bằng chứng thực chứng.
5. **Bidirectional Neural Synapse Loop (Vòng Lặp Phản Hồi Hai Chiều)**:  
   Thiết lập cầu nối phản hồi động giữa `aiagent-review` và `aiagent-test-crafting`. Mọi cảnh báo tĩnh Critical/High được tự động biên dịch thành **Proof-of-Concept Failing Test**. Nhờ đó, defect được thực chứng trên môi trường chạy thật, chấm dứt tranh cãi cảm tính.
6. **Verify Before Reuse & Latent Risk Disclosure (Kiểm Tra Trước Khi Tái Sử Dụng)**:
   Trước khi tái sử dụng hàm/facade có sẵn, agent bắt buộc đọc thân hàm để kiểm tra side-effect, transaction boundary, concurrency và edge case. Nếu phát hiện lỗi hoặc rủi ro tiềm ẩn ở code cũ tái sử dụng, bắt buộc công bố rõ trong chat và mục `Reused Code Latent Issues` của Delivery Report.
7. **Spec Review Gate & Pre-Implementation Gate (Chốt Đa Tầng Trước Thi Công)**:
   Khi nghiệp vụ có công thức phức tạp, xử lý hàng loạt hoặc tài nguyên dùng chung, `flow-spec-review` thẩm định từng bước và surface trạng thái `OPEN (BLOCKING)`. `plan-agent` chặn lên plan nếu `Clarification Rounds: 0` (không bypass) hoặc còn mục `BLOCKING`, và sinh `## Pre-Implementation Gate` để `implement-agent` kiểm bắt buộc trước khi viết bất kỳ dòng code nào.

---

### 3.3. Cơ Chế Xử Lý Đồng Thời & Đồng Bộ Đa Cụm (Multi-Node Safety)

```text
 [Client / POS Offline]                     [Cloud Cluster / Hangfire]
         │                                               │
         ▼                                               ▼
┌───────────────────────────────┐               ┌─────────────────────────────────┐
│  CAP Quota Partitioning       │               │  Dual-Bound Lock Protection     │
│  - Giao hạn ngạch độc lập     │               │  - Linked Cts (30s từng item)   │
│  - Trừ Atomic CAS tại chỗ     │               │  - Run Budget (thoát trước lock)│
└──────────────┬────────────────┘               └────────────────┬────────────────┘
               │                                                 │
               ▼                                                 ▼
┌───────────────────────────────┐               ┌─────────────────────────────────┐
│  Air-Gapped Stream (.jsonl.gz)│               │  True Bulk Network Transport    │
│  - Raw UTF-8 bytes SHA-256    │──────────────>│  - 1 payload NDJSON thay N+1    │
│  - Constant-time HMAC verify  │               │  - Dưới 250ms cho cả batch      │
└───────────────────────────────┘               └────────────────┬────────────────┘
                                                                 │
                                                                 ▼
                                                ┌─────────────────────────────────┐
                                                │  Causal Dependency Staging      │
                                                │  - Giữ Redeem chờ Earn đến      │
                                                │  - Triệt tiêu thu hồi quà oan   │
                                                └─────────────────────────────────┘
```

---

## 4. Hướng Dẫn Cài Đặt (Installation Guide)

### 4.1. Cài Đặt Toàn Cục Ăn Toàn Bộ Dự Án (Global / User Level - Khuyên Dùng)

Để cài đặt 1 lần duy nhất cho toàn bộ máy tính, mọi thư mục và dự án C# mở lên đều tự động có sẵn AIAgent:

#### Trên Claude Code:

Cài đặt trực tiếp vào scope người dùng toàn cục:

```bash
claude plugin install aiagent --marketplace Quanghau123/AIAgent --scope user
```

*(Hoặc gõ trực tiếp trong cửa sổ Claude Code: `/plugin install aiagent --marketplace Quanghau123/AIAgent --scope user`)*

#### Trên Codex:

Codex sử dụng lệnh `plugin marketplace add` và `plugin add`:

```bash
codex plugin marketplace add Quanghau123/AIAgent
codex plugin add aiagent@aiagent
```

*(Lệnh này tải marketplace và cài đặt plugin `aiagent` vào cache người dùng tại `~/.codex/plugins/cache/`, áp dụng cho toàn bộ workspace).*

#### Trên Antigravity:

Cài đặt trực tiếp qua `agy` CLI từ GitHub hoặc thư mục local đã clone:

```bash
# Cài từ GitHub repository
agy plugin install https://github.com/Quanghau123/AIAgent

# Hoặc cài từ thư mục local đã clone (không kèm .git trên Windows)
agy plugin install /path/to/AIAgent-staged
```

*(Sau khi cài, plugin hiển thị trong mục **Customizations > Installed** trên Antigravity App để bật/tắt hoặc quản lý. Lưu ý trên Windows: chạy `agy plugin install .` trực tiếp trên Git working tree có chứa `.git` hoặc worktrees có thể gặp lỗi `Access is denied` khi rename; hãy cài qua URL GitHub hoặc copy sạch plugin sang thư mục tạm không có `.git` rồi cài).*

---

### 4.2. Cài Đặt Riêng Lẻ Cho Từng Dự Án (Project Level)

- **Claude Code**: Chạy lệnh tại thư mục dự án:
  ```bash
  /plugin install aiagent --marketplace Quanghau123/AIAgent
  ```

  *(Dùng thử local: `claude --plugin-dir /path/to/AIAgent`)*
- **Codex**: Thêm vào `.agents/plugins/marketplace.json` của workspace hiện tại:
  ```json
  {
    "plugins": [{ "name": "aiagent", "source": { "type": "git", "url": "https://github.com/Quanghau123/AIAgent.git" } }]
  }
  ```
- **Antigravity**: Clone plugin vào thư mục chia sẻ trong repo (ví dụ `tools/plugins/`) rồi khai báo trong `.agents/plugins.json` của workspace (hoặc đặt trực tiếp tại `.agents/plugins/aiagent/`):
  ```json
  {
    "entries": [
      { "path": "tools/plugins" }
    ]
  }
  ```

---

### 4.3. Quản lý phiên bản cố định (Version pin)

Luôn ghim mã release tag hoặc commit hash cố định (`version pin`) trong cấu hình của dự án. Kiểm thử phiên bản mới trên môi trường thử nghiệm trước khi nâng phiên bản chính thức.

---

## 5. Hướng Dẫn Sử Dụng (Usage Guide)

AIAgent hỗ trợ **2 chế độ vận hành linh hoạt** trên cả Claude Code, Codex và Antigravity.

> **Lưu ý cú pháp giữa các nền tảng**:
> - **Trên Claude Code**: Kích hoạt bằng dấu `/` kèm tiền tố plugin `aiagent:` (ví dụ: `/aiagent:aiagent-flow` hoặc dạng ngắn `/aiagent-flow`, gọi trực tiếp skill kỹ thuật: `/aiagent:code-ef-core`).
> - **Trên Codex**: Kích hoạt bằng dấu `$` (ví dụ: `$aiagent:aiagent-flow` hoặc `$aiagent:code-ef-core`). Bạn cũng có thể yêu cầu bằng ngôn ngữ tự nhiên: *"Dùng aiagent flow để..."*, *"Rà soát code theo chuẩn aiagent-review..."*. Dấu `/` trong Codex là menu lệnh hệ thống của client.
> - **Trên Antigravity**: Kích hoạt skill bằng dấu `/` (ví dụ: `/aiagent-flow`, `/aiagent-fast`, `/aiagent-review`, `/aiagent-test-crafting`, `/aiagent-setup`) hoặc nhắc trực tiếp tên skill trong prompt (ví dụ: *"Dùng skill aiagent-flow để..."*). Các rules (`rules/AGENTS.md`, `rules/skills-routing.md`) và 5 subagents (`agents/*.md`) tự động được nạp cùng plugin.

---

### 5.1. Chế Độ 1: Workflow Tự Động (Điều Phối Toàn Trình - Khuyên Dùng)

Đây là cách sử dụng nhanh và hiệu quả nhất cho công việc hằng ngày. Bạn chỉ cần kích hoạt 1 trong 5 lệnh điều phối chính. Agent sẽ tự động khảo sát codebase và **tự động nạp đúng kỹ năng cần thiết từ kho 43 skills** mà bạn không cần nhớ từng lệnh lẻ:

- **Lập trình khẩn cấp (Fast-Track / Code Nhanh)**:
  - Claude Code: `/aiagent:aiagent-fast [yêu cầu]` *(hoặc `/aiagent-fast`)*
  - Codex: `$aiagent:aiagent-fast [yêu cầu]` *(hoặc gõ: `Code nhanh...`)*
  - *Chức năng*: Xử lý khẩn cấp các task gấp, hotfix production, micro-feature với zero-doc footprint, bỏ qua các tầng tài liệu trung gian cồng kềnh nhưng vẫn giữ trọn vẹn an toàn mã nguồn.

- **Điều phối toàn trình**:
  - Claude Code: `/aiagent:aiagent-flow [yêu cầu]` *(hoặc `/aiagent-flow`)*
  - Codex: `$aiagent:aiagent-flow [yêu cầu]` *(hoặc gõ: `Dùng aiagent flow để...`)*
  - *Chức năng*: Tự động phân tích yêu cầu vào đúng 1 trong 6 nhánh xử lý (Tính năng mới, Mở rộng, Bugfix, Refactor, Review, Khảo sát). Tự động điều phối từ khâu BA, thiết kế giải pháp, lập plan, viết code, chạy test cho đến xuất báo cáo bàn giao.

- **Thiết kế kiểm thử 2 cổng & Săn lỗi nghiệp vụ**:
  - Claude Code: `/aiagent:aiagent-test-crafting [yêu cầu]` *(hoặc `/aiagent-test-crafting`)*
  - Codex: `$aiagent:aiagent-test-crafting [yêu cầu]` *(hoặc gõ: `Thiết kế testcase...`)*
  - *Chức năng*: Đóng vai trò Test Architect & Bug Hunter. Rào trước kịch bản lỗi, quét vỡ lan và làm rõ nghiệp vụ ở Gate 1 (Pre-Code), nghiệm thu hộp đen thực chứng ở Gate 2 (Pre-QC).

- **Rà soát chất lượng 5 chiều (Read-Only)**:
  - Claude Code: `/aiagent:aiagent-review [phạm vi]` *(hoặc `/aiagent-review`)*
  - Codex: `$aiagent:aiagent-review [phạm vi]` *(hoặc gõ: `Chạy aiagent review trên diff hiện tại`)*
  - *Chức năng*: Thực hiện rà soát chất lượng mã nguồn 5 chiều (Kiến trúc, Hiệu năng, Bảo mật, Độc lập luồng, Cú pháp) trên working diff hoặc PR ở chế độ Read-Only an toàn tuyệt đối.

- **Cấu hình & Tích hợp nhanh**:
  - Claude Code: `/aiagent:aiagent-setup` *(hoặc `/aiagent-setup`)*
  - Codex: `$aiagent:aiagent-setup`
  - *Chức năng*: Hướng dẫn kiểm tra và cấu hình nhanh Project Binding cho dự án C# hiện tại.

---

### 5.2. Chế Độ 2: Gọi Trực Tiếp Kỹ Năng Chuyên Sâu (Direct Skill Execution)

Khi cần xử lý ngay một tác vụ kỹ thuật cụ thể mà không cần chạy full workflow, bạn có thể gọi trực tiếp từng skill qua cú pháp:
- **Trên Claude Code**: `/aiagent:<tên-skill> [yêu cầu]`
- **Trên Codex**: `$aiagent:<tên-skill> [yêu cầu]` *(hoặc nhắc tên skill trong prompt)*

*(Ví dụ: `$aiagent:code-ef-core Tối ưu hóa truy vấn lấy danh sách đơn hàng kèm phân trang không tracking` hoặc `$aiagent:code-concurrency-patterns Viết hàm trừ tồn kho chống bán âm bằng SQL CAS`)*

---

### 5.3. Bảng Tra Cứu Toàn Bộ 43 Kỹ Năng Kỹ Thuật (Full Skills Catalog)

Kho 43 kỹ năng của AIAgent được chuẩn hóa thành 5 nhóm chuyên biệt. Cả Agent lẫn người dùng đều có thể tra cứu và kích hoạt chính xác *(lưu ý: trên Codex thay `/` bằng `$`, trên Antigravity dùng `/<tên-skill>` hoặc nhắc tên skill trong prompt)*:

#### Nhóm Entrypoints: Điều Phối Luồng & Thiết Lập (5 Entrypoint Skills)

| Lệnh Gọi (Claude / Codex) | Tên Kỹ Năng | Mục Đích & Công Dụng | Khi Nào Nên Dùng? |
| :--- | :--- | :--- | :--- |
| `/aiagent:aiagent-fast`<br>*(hoặc `/aiagent-fast`)*<br>`$aiagent:aiagent-fast` | AIAgent Fast-Track (Code Nhanh) | Quy trình Fast-Track giải quyết task khẩn cấp, hotfix, micro-feature với zero-doc footprint. | Khi cần xử lý gấp sự cố production, hotfix hoặc thay đổi nhỏ cần code ngay. |
| `/aiagent:aiagent-flow`<br>*(hoặc `/aiagent-flow`)*<br>`$aiagent:aiagent-flow` | AIAgent Flow Orchestration | Kích hoạt cây quyết định động 6 nhánh, tự động nạp các skill chuyên môn theo quy trình. | Khi bắt đầu làm tính năng mới, sửa bug, refactor hoặc khảo sát. |
| `/aiagent:aiagent-test-crafting`<br>*(hoặc `/aiagent-test-crafting`)*<br>`$aiagent:aiagent-test-crafting` | AIAgent Test Crafting & Dual-Gate | Nhạc trưởng thiết kế kiểm thử 2 cổng, quét vỡ lan và săn lỗi nghiệp vụ chống lọt bug sang QC. | Khi chuẩn bị sửa code, thiết kế testcase, hoặc nghiệm thu trước khi bàn giao QC. |
| `/aiagent:aiagent-review`<br>*(hoặc `/aiagent-review`)*<br>`$aiagent:aiagent-review` | AIAgent 5D Code Review | Rà soát chất lượng mã nguồn 5 chiều toàn diện ở chế độ Read-Only an toàn tuyệt đối. | Khi muốn kiểm tra chất lượng code diff hoặc trước khi merge PR. |
| `/aiagent:aiagent-setup`<br>*(hoặc `/aiagent-setup`)*<br>`$aiagent:aiagent-setup` | AIAgent Setup & Binding | Cấu hình nhanh Project Binding, nhận diện Base classes và cấp quyền cho dự án mới. | Khi mới mở một dự án C# mới chưa cấu hình AIAgent. |

#### Nhóm A: Kỹ Thuật Viết Code & Mẫu Cấu Trúc (10 Coding Skills)

| Lệnh Gọi Trực Tiếp | Tên Kỹ Năng | Mục Đích & Công Dụng | Khi Nào Nên Dùng? |
| :--- | :--- | :--- | :--- |
| `/aiagent:code-clean-pragmatic` | Clean & Pragmatic Code | Chuẩn viết code phẳng (Flat code), triệt tiêu if-else và try-catch lồng nhau, ghi chú tiếng Anh $\le$ 4 dòng bảo vệ bất biến. | Khi viết code mới hoặc refactor để code dễ đọc, dễ maintain. |
| `/aiagent:code-api-design` | API & Controller Design | Chuẩn thiết kế REST API, Controller routing, binding DTO, response wrapper chuẩn và phân quyền endpoint. | Khi tạo mới hoặc chuẩn hóa các API Controller/Endpoints. |
| `/aiagent:code-module-structure` | Module Structure | Chuẩn tổ chức thư mục theo Bounded Context (Entities, Requests, Responses, Services, Validations, Mappings). | Khi tạo module mới hoặc tái cấu trúc project tránh God Class. |
| `/aiagent:code-ef-core` | EF Core Data Access | Chuẩn cấu hình Fluent API, quan hệ 1-N/N-N, tối ưu `AsNoTracking`, `ProjectTo`, bulk delete/update và chặn lỗi N+1. | Khi thiết kế Entity, cấu hình DbContext hoặc tối ưu query DB. |
| `/aiagent:code-repository` | Repository & UnitOfWork | Phân định ranh giới transaction, chuẩn hóa các thao tác CRUD và bảo vệ tính toàn vẹn dữ liệu. | Khi thao tác truy xuất dữ liệu qua lớp Repository. |
| `/aiagent:code-validations` | FluentValidation Rules | Chuẩn hóa validation với `CascadeMode.Stop`, tách biệt Input validation (format/rỗng) và Business validation (tồn tại DB). | Khi kiểm tra tính hợp lệ của Request DTO đầu vào. |
| `/aiagent:code-concurrency-patterns` | Concurrency & Race Condition | Chống race condition: 100% SQL Atomic CAS cho đơn DB, In-Memory Queue, phân biệt rõ Local Lock vs Distributed Lock. | Khi xử lý trừ tồn kho, số dư ví, đặt vé, chống click đúp. |
| `/aiagent:code-automapper` | AutoMapper Profiles | Chuẩn hóa ánh xạ Entity $\leftrightarrow$ DTO, tối ưu chiếu dữ liệu với `ProjectTo<T>` trực tiếp xuống DB. | Khi chuyển đổi dữ liệu giữa các tầng mà không tốn RAM. |
| `/aiagent:code-dependency-injection` | Dependency Injection | Đăng ký Service Lifetime chuẩn (Scoped, Singleton, Transient), tránh captive dependency, module DI scanner. | Khi đăng ký service mới vào IoC Container. |
| `/aiagent:code-unit-test` | Focused Unit Testing | Viết 3-5 bài test tập trung vào logic nghiệp vụ cốt lõi, công thức tính toán và máy trạng thái (xUnit, NSubstitute). | Khi viết kiểm thử tự động cho service/logic quan trọng. |

#### Nhóm B: Hạ Tầng Phân Tán & Đa Cụm (10 Infrastructure Skills)

| Lệnh Gọi Trực Tiếp | Tên Kỹ Năng | Mục Đích & Công Dụng | Khi Nào Nên Dùng? |
| :--- | :--- | :--- | :--- |
| `/aiagent:infra-redis` | Redis & Lock Tinh Gọn | Định dạng Redis Key chuẩn, TTL an toàn, Atomic Counter, Lock phân tán tinh gọn ($< 500ms$), chống Zombie Lock. | Khi cần cache phân tán, đếm rate limit hoặc khóa đa node. |
| `/aiagent:infra-cache` | Cache Invalidation & Stampede | Chiến lược Cache-Aside, Single-Flight Lock bảo vệ Hot Key, xóa cache 1-lần sau commit transaction. | Khi xây dựng tầng cache hiệu năng cao, chống sập DB khi hết hạn. |
| `/aiagent:infra-background-jobs` | Background Jobs & Worker | Thiết kế Hangfire/Quartz/BackgroundService với cơ chế retry an toàn, idempotency key chống chạy trùng lặp. | Khi xử lý tác vụ chạy ngầm, gửi email, đồng bộ dữ liệu định kỳ. |
| `/aiagent:infra-distributed-sync` | Distributed Data Sync | Đồng bộ dữ liệu đa cụm / Offline POS, Outbox pattern, truyền tải batch NDJSON stream nén an toàn. | Khi đồng bộ dữ liệu giữa POS offline và Cloud server. |
| `/aiagent:infra-elasticsearch` | Elasticsearch Search & Index | Thiết kế Index Mapping, Alias xoay vòng, Bulk indexing và đồng bộ ranh giới dữ liệu từ SQL sang ES. | Khi cần tìm kiếm toàn văn (full-text search) tốc độ cao. |
| `/aiagent:infra-file-storage` | Object Storage & Upload | Xử lý upload/download file an toàn qua S3/MinIO, pre-signed URL, kiểm tra mime-type và đồng bộ metadata. | Khi xây dựng tính năng upload ảnh, tài liệu, video. |
| `/aiagent:infra-logging` | Structured Logging (Serilog) | Ghi log có cấu trúc, gắn Correlation ID xuyên suốt luồng, tự động che dữ liệu nhạy cảm (PII, Password, Secret). | Khi cấu hình logging chẩn đoán lỗi trên môi trường production. |
| `/aiagent:infra-mqtt` | MQTT Messaging Client | Đóng gói MQTT client, quản lý Topic routing, QoS, cơ chế tự động kết nối lại khi rớt mạng. | Khi giao tiếp thiết bị IoT hoặc bắn thông báo realtime. |
| `/aiagent:infra-dotnet-build-recovery` | .NET Build Recovery | Tự động chẩn đoán và khắc phục lỗi `dotnet build/test` bị kẹt do khóa file `bin/obj` hoặc compiler server treo. | Khi build/test gặp lỗi xung đột tiến trình hoặc file lock. |
| `/aiagent:infra-e2e-verification` | Live Backend E2E Verification | Quy trình E2E cô lập qua env vars trên DB/Redis Stream/Worker/Broker thật, đối chiếu 3-Way Truth Check và cleanup hậu kiểm. | Khi tái hiện bug production, verify sửa lỗi Before/After hoặc hồi quy luồng đa dịch vụ. |

#### Nhóm C: Quy Trình Vận Hành & Thiết Kế (5 Operating Procedures)

| Lệnh Gọi Trực Tiếp | Tên Kỹ Năng | Mục Đích & Công Dụng | Khi Nào Nên Dùng? |
| :--- | :--- | :--- | :--- |
| `/aiagent:ops-project-discovery` | Khảo Sát Kiến Trúc Dự Án | Đọc và lập ma trận quy ước hiện có của dự án (Base classes, DB, Wrapper, Logger), giải quyết xung đột rule. | Khi bắt đầu làm việc trên một codebase mới. |
| `/aiagent:ops-facade-reuse` | Tái Sử Dụng Hạ Tầng Sẵn Có | Dò tìm và tái sử dụng các facade, helper, service dùng chung có sẵn trong repo; ngăn chặn viết code trùng lặp. | Trước khi định viết mới một service hay utility chung. |
| `/aiagent:ops-solution-design` | Thiết Kế Giải Pháp Kỹ Thuật | Phân tích bài toán, đánh giá độ phức tạp $O(n)$, rủi ro vận hành, cân nhắc trade-off và chia nhỏ phase thực thi. | Trước khi bắt tay vào triển khai các tính năng lớn, phức tạp. |
| `/aiagent:ops-message-convention` | Quy Ước Thông Điệp & Mã Lỗi | Chuẩn hóa thông báo lỗi/thành công, tích hợp `Messages<T>` hoặc Localizer, ngăn chặn hardcode chuỗi ký tự. | Khi viết response API, bẫy lỗi exception hoặc thông báo. |
| `/aiagent:ops-code-review-checklist` | Checklist Kiểm Duyệt 15 Tiêu Chí | Bảng đối soát 15 tiêu chí khắt khe về Kiến trúc, Hiệu năng, Bảo mật, N+1 query, Race condition, Memory leak. | Khi review code trước khi tạo PR hoặc merge code. |

#### Nhóm D: Phân Tích Luồng & Hồ Sơ Bàn Giao (13 Flow & Documentation Skills)

| Lệnh Gọi Trực Tiếp | Tên Kỹ Năng | Mục Đích & Công Dụng | Khi Nào Nên Dùng? |
| :--- | :--- | :--- | :--- |
| `/aiagent:flow-requirements-elicitation` | Thu Thập & Làm Rõ Yêu Cầu | Đặt câu hỏi chất vấn sâu theo vai trò BA để làm rõ nghiệp vụ, trường hợp biên (edge cases) và quy tắc ngầm. | Khi yêu cầu của người dùng còn sơ sài hoặc chưa rõ ràng. |
| `/aiagent:flow-spec-review` | Thẩm Định Đặc Tả Liên Ngành BA–Dev–QC | Phản biện spec theo 5 trục (ISO 29148/Decision Table, Big-O số học cho BA/QC, Scale/Incremental CRUD, SFMEA/Lock Contention, Test cô lập) và đặt mục "Vấn đề cần làm rõ và thảo luận" cuối từng bước. | Khi rà soát tài liệu BA hoặc chuẩn hóa yêu cầu phức tạp trước khi lên plan/code. |
| `/aiagent:flow-task-breakdown` | Phân Rã Công Việc | Bóc tách yêu cầu nghiệp vụ thành các task kỹ thuật độc lập, có thể build và test độc lập theo từng phase. | Khi lập kế hoạch thi công chi tiết. |
| `/aiagent:flow-old-flow-analysis` | Phân Tích Dò Vết Luồng Cũ | Dò chuỗi gọi hàm kế thừa (Call chain), các điểm chạm DB/Redis, luồng dữ liệu vào-ra của mã nguồn hiện tại. | Khi sửa bug hoặc mở rộng chức năng trên luồng code cũ. |
| `/aiagent:flow-plan-output` | Xuất Kế Hoạch Thi Công | Chuẩn hóa file kế hoạch thi công vào `docs/plans/<slug>-plan.md` kèm theo cổng duyệt (Gate Review). | Khi hoàn tất thiết kế và sẵn sàng cho user duyệt plan. |
| `/aiagent:flow-requirements-output` | Xuất Đặc Tả Yêu Cầu | Chuẩn hóa tài liệu nghiệp vụ vào `docs/requirements/<slug>-requirement.md`. | Khi cần lưu trữ tài liệu đặc tả chức năng. |
| `/aiagent:flow-new-flow-output` | Xuất Mô Tả Luồng Mới | Chuẩn hóa tài liệu mô tả luồng thực thi mới vào `docs/new_flows/<slug>-new-flow.md`. | Sau khi triển khai xong tính năng để team nắm luồng. |
| `/aiagent:flow-test-guide-output` | Xuất Hướng Dẫn Kiểm Thử | Xuất tài liệu hướng dẫn test thực chiến (cURL, DB seed, Expected result) vào `docs/Test/<slug>-test-guide.md`. | Khi bàn giao cho QA hoặc lập quy trình tự nghiệm thu. |
| `/aiagent:flow-delivery-report` | Xuất Báo Cáo Bàn Giao | Xuất báo cáo nghiệm thu tổng kết (những gì đã làm, kết quả test, git diff, blocker) vào `docs/report/<slug>.md`. | Khi kết thúc một task/phiên làm việc. |
| `/aiagent:flow-onboard` | Trang Giải Trình & Onboard Tương Tác | Dựng trang giải trình một file HTML đa ngữ (`stepper`/`scroll`/`onepage`/slides), 15 loại hình động, chống bịa số liệu kèm báo lại nguồn. | Khi giải thích luồng nghiệp vụ, sự cố RCA hoặc tài liệu cho PM/BA/QC/khách/người mới. |
| `/aiagent:flow-risk` | Quản Lý Rủi Ro Kỹ Thuật | Ghi nhận các rủi ro kỹ thuật, quyết định mở và phương án dự phòng vào `docs/risks/`. | Khi gặp vấn đề kỹ thuật lớn cần theo dõi. |
| `/aiagent:flow-humanizer` | Tối Ưu Hóa Giao Tiếp | Tinh chỉnh câu trả lời súc tích, tự nhiên, mang tính chuyên gia công nghệ, loại bỏ văn phong máy móc. | Khi trao đổi và trình bày thông tin với người dùng. |
| `/aiagent:flow-skill-creator` | Bộ Khuôn Mẫu Tạo Skill Mới | Hướng dẫn định dạng và chuẩn mực để người dùng tạo thêm kỹ năng mới cho AIAgent. | Khi muốn mở rộng thêm kỹ năng mới vào plugin. |

---

### 5.4. Hướng dẫn tích hợp nhanh 5 phút (Quickstart)

Xem chi tiết hướng dẫn cài đặt và cấu hình cấp quyền tự động cho dự án C# tại:
👉 [QUICKSTART_INTEGRATION.md](docs/QUICKSTART_INTEGRATION.md)

### 5.5. Nâng cấp phiên bản mới (Update Guide)

Khi repository AIAgent có các tính năng hoặc cải tiến mới được push lên GitHub, chạy các lệnh sau để cập nhật phiên bản mới nhất trên máy:

#### Trên Claude Code:

1. Cập nhật cache marketplace:
   ```bash
   claude plugin marketplace update aiagent
   ```
2. Cập nhật plugin lên bản mới:
   ```bash
   claude plugin update aiagent --scope user
   ```

   *(Hoặc gõ trực tiếp trong cửa sổ chat: `/plugin update aiagent`)*

#### Trên Codex:

1. Kéo bản cập nhật mới nhất từ Git marketplace:
   ```bash
   codex plugin marketplace upgrade aiagent
   ```
2. Cập nhật plugin đã cài đặt:
   ```bash
   codex plugin add aiagent@aiagent
   ```

#### Trên Antigravity:

Cài đặt lại từ repo hoặc thư mục mới nhất để cập nhật bundle *(trên Windows nên đóng Antigravity IDE trước khi chạy ở terminal ngoài để tránh file watcher khóa thư mục `~/.gemini/config/plugins/aiagent` gây `Access is denied`)*:

```bash
agy plugin install https://github.com/Quanghau123/AIAgent
agy plugin list
```

#### Hoàn tác an toàn (rollback):

Khi cần quay về phiên bản cũ, chỉ cần chỉ định release tag hoặc commit hash cố định (`version pin`) trong cấu hình để đưa plugin về bản ổn định mà không ảnh hưởng tới mã nguồn dự án. Lệnh diff và đối soát được quản lý an toàn qua Git.

---

## 6. Thư Viện Vận Hành & Chính Sách Bảo Mật

- **Thư viện tham khảo kỹ thuật**: Các hướng dẫn xử lý sự cố Git, .NET, EF Core và PostgreSQL được lưu trữ tại [developer reference library](docs/references/README.md).
- **Chính sách dữ liệu công khai**: Kho lưu trữ này tuân thủ nghiêm ngặt [public data policy](docs/PUBLIC_DATA_POLICY.md), không chứa secret, thông tin nội bộ hay đường dẫn máy cục bộ.
- **Quy trình phát hành & đồng bộ phiên bản**: `CHANGELOG.md` là Single Source of Truth cho phiên bản release. Phiên bản chỉ được nâng khi có bản phát hành mới có chủ đích. Trước khi release, chạy script đồng bộ tự động để cập nhật manifest (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` và `.antigravity-plugin/plugin.json`):
  ```bash
  # Kiểm tra đồng bộ trước khi phát hành
  python scripts/sync_plugin_version.py --check

  # Đồng bộ phiên bản sang tất cả manifest
  python scripts/sync_plugin_version.py
  ```
- **Kiểm thử tự động**:

```bash
python -m unittest discover -s tests -p "test_*.py"
agy plugin validate .
claude plugin validate .
```

---

## Giấy Phép (License)

Phát hành theo giấy phép [MIT](LICENSE).
