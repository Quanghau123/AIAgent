# FLOW.md - Request Routing And Dynamic Lifecycle

File này là router trung tâm định hướng toàn bộ hoạt động của Codex và AIAgent. Mục tiêu cốt lõi: **Chọn đúng ngữ cảnh, tối ưu token, và vận hành theo cây quyết định 6 nhánh linh hoạt thay vì ép buộc một quy trình thác nước cứng nhắc.**

---

## 1. Cây Phân Nhánh Quyết Định Động (6-Branch Dynamic Tree)

Khi nhận bất kỳ yêu cầu nào từ người dùng, Agent lập tức phân loại vào 1 trong 6 nhánh sau:

```text
                               ┌────────────────────────────────────────────────────────┐
                               │               BƯỚC 0: INTAKE & ROUTING                 │
                               │        Phân loại chính xác bản chất yêu cầu ngay cửa   │
                               └──────────────────────────┬─────────────────────────────┘
                                                          │
     ┌───────────────────┬───────────────────┬────────────┴───────┬───────────────────┬───────────────────┐
     │                   │                   │                    │                   │                   │
┌────▼──────────────┐ ┌──▼───────────────┐ ┌─▼──────────────────┐ ┌──▼───────────────┐ ┌─▼─────────────────┐ ┌─▼─────────────────┐
│     NHÁNH 1       │ │     NHÁNH 2      │ │      NHÁNH 3       │ │     NHÁNH 4       │ │     NHÁNH 5       │ │     NHÁNH 6       │
│  TÍNH NĂNG MỚI    │ │  MỞ RỘNG / DELTA │ │  SỬA LỖI (BUGFIX)  │ │   REFACTORING /   │ │    REVIEW CODE    │ │ KHẢO SÁT / SPIKE  │
│   (New Feature)   │ │  (Enhancement)   │ │  (Defect Repair)   │ │  NỢ KỸ THUẬT      │ │  & AUDIT (Review) │ │   (Exploration)   │
└────┬──────────────┘ └──┬───────────────┘ └─┬──────────────────┘ └──┬────────────────┘ └──┬────────────────┘ └──┬────────────────┘
     │                   │                   │                    │                   │                   │
     ▼                   ▼                   ▼                    ▼                   ▼                   ▼
• Elicit & Gap Check • Blast Radius Scan • Repro Fail Test/Log• Test Safety Net   • Diff / PR Scope   • Codebase Discovery
• Spec Review + ADR• Old Flow Inspect  • Root Cause Analysis• Invariant Protect • 5-Dimension Audit • Trade-Off Matrix
• Database Baseline  • Delta Spec (Đổi)  • Surgical Patch     • Step Refactoring  • Severity Ranking  • Feasibility Report
• Full Spec & Invar  • Mini Plan (1-2)   • Regression Verify  • Zero Regression   • Before/After Code • (KHÔNG sinh doc
• Phased Plan Gate   • Implement & Test  • 3-line RCA Note    • Report Kiến Trúc  • READ-ONLY Gate       hay kế hoạch ảo)
• Implement & Tests
```

---

## 2. Kiến Trúc Mạng Lưới Dẫn Truyền Thần Kinh (Autonomous Neural Mesh Architecture)

Hệ thống AIAgent vận hành như một **Hệ Thần Kinh Tự Trị Phân Tán (Autonomous Neural Mesh)**. Các kỹ năng (skills) không hoạt động rời rạc mà liên tục trao đổi các xung tín hiệu thần kinh (Synaptic Signals). Nhờ đó, hệ thống tự điều phối, tự kiểm chứng và tự thích ứng linh hoạt theo độ khẩn cấp của bài toán.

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

### Các Khớp Nối Thần Kinh Cốt Lõi (Core Neural Synapses):
1. **Clarification & Ambiguity Synapse (Khớp Nối Làm Rõ & Chốt Điểm Mù — Interview-First Mode)**:
   Tại Stage 1 (Discovery & Requirements), hệ thống vận hành ở **Interview-First Mode** (Full Execution Autonomy chỉ áp dụng SAU KHI Spec/Plan đã được duyệt):
   - `flow-requirements-elicitation` / `ba-analyst` $\leftrightarrow$ `User (ask_question / chat)`: Turn 1 cấm ghi file requirement ngay (trừ khi user tường minh bypass), trả về tối đa 3–5 câu hỏi ưu tiên kèm lựa chọn đề xuất để user xác nhận.
   - `flow-spec-review`: Mọi mục `OPEN (BLOCKING)` phải được **surface trực tiếp** cho user qua `ask_question` / chat ngay lập tức (không chỉ ghi vào markdown).
   - **Mechanical Clarification Gate**: `orchestrator-agent` và `plan-agent` chặn lên plan nếu `**Clarification Rounds:**` của **target phase (`## Phase [N]`)** bằng `0` (không có `Bypassed by user`) hoặc thiếu (không dùng giá trị Phase 1 cho Phase 2+), hoặc `**Spec Review:** Has OPEN (BLOCKING)`, buộc đưa câu hỏi làm rõ ra cho user trước khi bàn giao sang `ops-solution-design` $\rightarrow$ `plan-agent`.
   - **Branch 2 (Delta) Ambiguity Check**: Sau `Blast Radius Scan`, nếu edge case, validation rule hoặc tác động nghiệp vụ còn mờ, BẮT BUỘC dừng làm rõ với user qua `ask_question` / chat trước khi chốt `Delta Spec` / `Mini Plan`.
2. **Shift-Left Invariant Probing (Thăm Dò Bất Biến Nghiệp Vụ Sớm)**: 
   Trước khi bất kỳ dòng code nào được viết, `Gate 1` kích hoạt Bộ Lọc 6 Chiều và đo đạc Call Chain qua LSP để khóa cứng các điều kiện biên. Nếu phát hiện điểm mờ nghiệp vụ, **Ambiguity Gate** của `Gate 1` đồng bộ trực tiếp với **Clarification & Ambiguity Synapse**: dừng lại và surface câu hỏi trực tiếp tới user qua `ask_question` / chat thay vì tự suy đoán.
3. **Adaptive Latency Reflex / Tiered Throttle Gate (Phản Xạ Thích Ứng Phân Tầng)**:
   - *Full-Scan Mode (Deep Probing):* Dành cho Feature/Refactor. Phân tích đầy đủ 6 trục, BVA, SFDIPOT, sinh ma trận kiểm thử chi tiết.
   - *Rapid-Synapse Mode (Micro-Gate):* Dành riêng cho Hotfix/Fast-Track (P0/P1). Tự động co ngắn quy trình: chỉ quét LSP callers (≤ 30s) + viết 1 bài test tái hiện lỗi (Red $\rightarrow$ Green), zero-doc footprint, loại bỏ hoàn toàn nguy cơ làm chậm tiến độ khẩn cấp.
4. **Mechanical Black-Box Enforcement & Verification Gate (Khóa Ràng Buộc Hộp Đen & Bằng Chứng Kiểm Thử)**:
   Khớp nối giữa `Gate 2` và `flow-test-guide-output` / `flow-delivery-report` là khóa cơ học một chiều. Mọi task sửa/viết code BẮT BUỘC chạy lệnh build/test thực tế và đính kèm tóm tắt log pass (tên lệnh, số case pass/fail, exit code) cùng Entity/DB/Outbox state assertion — **CẤM báo xong suông** (nếu repo không có test runner hoặc bị chặn môi trường, phải ghi rõ lý do chặn + lệnh build/smoke check thay thế đã chạy).
5. **Bidirectional Neural Synapse Loop (Vòng Lặp Phản Hồi Hai Chiều)**:
   Thiết lập liên kết sống giữa `aiagent-review` $\leftrightarrow$ `aiagent-test-crafting`. Khi review phát hiện nghi vấn Critical/High về Race Condition, IDOR hay Data Leak, hệ thống không chỉ ghi nhận bằng chữ. Xung thần kinh lập tức kích hoạt `aiagent-test-crafting` sinh testcase phản chứng thực nghiệm (Proof-of-Concept Failing Test) để xác minh trên code thật. Với PR/branch audit chỉ-đọc, testcase phải chạy trong scratchpad/worktree cô lập và bị dọn ngay sau khi có evidence; không được làm bẩn branch review.

---

## 3. Quy Chuẩn Vận Hành Chi Tiết Cho Từng Nhánh

### 🌿 Nhánh 1: TÍNH NĂNG MỚI (New Feature / Non-Trivial)
- **Dấu hiệu**: Feature hoàn toàn mới, module mới, schema DB mới, nghiệp vụ phức tạp.
- **Tài liệu đọc**: `AGENTS.md`, `CODEX.md`, `docs/ba/*` (nếu có), skills `flow-spec-review`, `ops-solution-design`, `code-ef-core`, `code-repository`, `flow-task-breakdown`.
- **Vòng đời thực thi**:
  1. *BA Elicitation & Gap Check (Interview-First Mode)*: Làm rõ đủ **7 dimensions**, chất vấn các điểm hở (edge cases, timeout, error states). Nếu tài liệu BA dài (> 250 dòng / > 12 KB) hoặc là transcript thô, bắt buộc shard bằng `shard_doc.py` và đọc tuần tự đủ `N/N` shards trước khi chốt. Turn 1 của `ba-analyst` KHÔNG ghi file requirement ngay (trừ khi user tường minh bypass); phải trả về 3–5 câu hỏi ưu tiên (kèm phương án đề xuất) để main assistant hỏi user qua `ask_question` / chat và chờ phản hồi.
  2. *Cross-Functional Spec Review (`skills/flow-spec-review`)*: Thẩm định đặc tả liên ngành BA–Dev–QC theo 5 trục (ISO 29148/Decision Table, quy đổi Big-O sang chi phí số cho BA/QC, Incremental CRUD vs tính lại toàn bộ, SFMEA/Lock Ordering, khả năng kiểm thử độc lập); đặt mục *"Vấn đề cần làm rõ và thảo luận"* ngay cuối từng bước và **surface trực tiếp mọi mục `OPEN (BLOCKING)` lên chat / `ask_question`** để user chốt ngay trước khi thiết kế giải pháp.
  3. *Mechanical Clarification Gate*: Kiểm tra metadata requirement (`**Clarification Rounds:** >= 1` hoặc `Bypassed by user`, và `**Spec Review:**` không phải `Has OPEN (BLOCKING)`). Chặn `ops-solution-design` / `plan-agent` nếu chưa qua cổng này.
  4. *Solution Design (ADR)*: Thiết kế giải pháp kỹ thuật, đánh giá trade-off (Outbox, Cache, Concurrency).
  5. *Database Design Baseline (Chuẩn Hóa CSDL)*: Thiết kế thực thể, bảng, khóa chính và khóa ngoại. Xác định quan hệ (1-N, N-N), Index phục vụ lọc, nullability và ma trận derived data trước khi viết code logic.
  6. *Full Spec & Invariants*: Đặc tả yêu cầu tại `docs/requirements/<slug>-requirement.md` (có `**Clarification Rounds:**` và `**Spec Review:**`) tích hợp phần thiết kế DB làm nền tảng.
  7. *Phased Plan & Gate*: Lập kế hoạch theo phase tại `docs/plans/<slug>-plan.md` (Phase 1 luôn là Database & Entities); **dừng chờ user duyệt plan**.
  8. *Implement & Delivery (Full Execution Autonomy sau khi duyệt Plan)*: Viết code kèm 3-5 unit test chất lượng (`code-unit-test`), cập nhật `docs/new_flows`, `docs/Test` và `docs/report`.

---

### 🌿 Nhánh 2: MỞ RỘNG / THÊM TÍNH NĂNG NHỎ (Enhancement / Delta)
- **Dấu hiệu**: Thêm field mới vào form/API cũ, thêm rule validation, bổ sung state vào flow có sẵn.
- **Tài liệu đọc**: Module hiện có, skill kỹ thuật liên quan, `docs/old_flows/*` (nếu cần trace).
- **Vòng đời thực thi**:
  1. *Blast Radius Scan*: Dùng Grep/LSP quét vùng chạm và các bên gọi (callers) của module hiện có.
  2. *Ambiguity Check / Clarification Gate (Interview-First)*: Ngay sau `Blast Radius Scan`, nếu edge case, validation rule hoặc tác động nghiệp vụ còn mờ, BẮT BUỘC dừng lại và làm rõ trực tiếp với user qua `ask_question` hoặc chat (tối đa 3–5 câu hỏi ưu tiên kèm lựa chọn đề xuất) trước khi chốt `Delta Spec` / `Mini Plan`.
  3. *Delta Spec*: Chỉ ghi nhận phần thay đổi (Trước đây $\rightarrow$ Bây giờ) và các bất biến cần giữ nguyên.
  4. *Mini Plan*: Kế hoạch ngắn gọn 1-2 bước thực thi.
  5. *Implement & Regression Verify*: Cập nhật code, bổ sung unit test cho case mới, kiểm tra hồi quy test cũ.
  6. *Sync Delivery*: Cập nhật nhẹ `docs/new_flows` và `docs/report`. Không viết tài liệu cồng kềnh.

---

### 🌿 Nhánh 3: SỬA LỖI (Bug Fix / Defect Repair) — *Cực Kỳ Tinh Gọn*
- **Dấu hiệu**: Lỗi runtime, sai kết quả tính toán, crash app, exception trên log.
- **Tài liệu đọc**: Log trace, class bị lỗi, test project liên quan, skill `code-unit-test`.
- **Vòng đời thực thi (Loại bỏ 100% thủ tục BA/Plan thừa thãi)**:
  1. *Repro*: Tái hiện lỗi bằng 1 bài Unit Test bị **FAIL (Red)** hoặc cô lập log trace.
  2. *Root Cause Analysis (RCA)*: Tìm chính xác dòng code gây lỗi và giải thích nguyên nhân gốc rễ.
  3. *Surgical Patch*: Vá lỗi tối thiểu, chỉ sửa đúng điểm gãy, tuyệt đối không refactor lan sang file khác.
  4. *Verify*: Chạy lại bài test trước đó thành **PASS (Green)**, bảo đảm không vỡ test cũ.
  5. *RCA Note*: Báo cáo 3 dòng: *Lỗi gì $\rightarrow$ Nguyên nhân ở đâu $\rightarrow$ Đã vá thế nào*.

---

### 🌿 Nhánh 4: TÁI CẤU TRÚC / NỢ KỸ THUẬT (Refactoring / Clean Code)
- **Dấu hiệu**: Code có mùi (smell), vi phạm SOLID, hàm dài, cần tách module hoặc tối ưu hiệu năng.
- **Tài liệu đọc**: `CODEX.md`, `skills/code-module-structure`, test suite hiện có.
- **Vòng đời thực thi**:
  1. *Test Safety Net*: Bắt buộc kiểm tra xem đã có unit test bọc hành vi hiện tại chưa. Nếu chưa, phải viết test trước.
  2. *Preserve Behavior*: Cam kết giữ nguyên 100% logic đầu ra và API contract.
  3. *Step-by-Step Refactor*: Tái cấu trúc từng bước nhỏ, chạy test liên tục sau mỗi thay đổi.
  4. *Zero Regression Audit*: Chứng minh toàn bộ test pass và diff chỉ mang tính cấu trúc.

---

### 🌿 Nhánh 5: REVIEW CODE & AUDIT CHẤT LƯỢNG (Code Review / Audit)
- **Dấu hiệu**: User yêu cầu review PR, audit diff branch, kiểm tra chất lượng code hoặc bảo mật.
- **Tài liệu đọc**: `skills/ops-code-review-checklist`, `skills/ops-message-convention`.
- **Vòng đời thực thi (Nguyên tắc Read-Only Tuyệt Đối)**:
  1. *Diff Intake*: Xác định vùng diff (`git diff main`, commit range hoặc PR file list).
  2. *5-Dimension Audit + Claims & Deletion Check*: Soi chiếu qua 5 trục (Tính đúng đắn, Hiệu năng/DB, Bất đồng bộ/Tài nguyên, Bảo mật/PII, Kiến trúc/Ranh giới) kết hợp đối chiếu tuyên bố PR với code thật (`Claims Check`) và kiểm tra xóa nhầm guard/logic cũ (`Deletion Check`).
  3. *Severity Ranking*: Xếp hạng phát hiện từ 🔴 Critical $\rightarrow$ 🟠 High $\rightarrow$ 🟡 Medium $\rightarrow$ 🟢 Low/Nit.
  4. *Before/After Code Fix*: Cung cấp code sửa mẫu trực quan cho từng phát hiện.
  5. *Verdict Gate*: Kết luận `Pass`, `Pass with notes`, hoặc `Needs changes`. **CẤM tự ý sửa code khi chưa có lệnh**; mọi PoC test (nếu chạy) phải thực hiện trong môi trường cô lập hoặc hoàn tác ngay, giữ working tree 100% sạch.

---

### 🌿 Nhánh 6: KHẢO SÁT / SPIKE / TƯ VẤN KỸ THUẬT (Exploration / Advisory)
- **Dấu hiệu**: Hỏi đáp kiến trúc, khảo sát luồng code hiện có, đánh giá tính khả thi, so sánh phương án/thư viện, rà soát rủi ro tiềm ẩn.
- **Tài liệu đọc**: BẮT BUỘC nạp bộ tứ luật nền từ Plugin Core (`${CLAUDE_PLUGIN_ROOT}` trên Claude Code, hoặc thư mục gốc của plugin `aiagent` trên Codex/Antigravity: `AGENTS.md`, `FLOW.md`, `CODEX.md`, `rules/skills-routing.md`). CẤM đọc file luật nền ở repository đích.
- **Vòng đời thực thi tuần tự 6 bước (The 6-Step Sequential Pipeline)**.

  1. *Bước 1 — Project Discovery*. BẮT BUỘC nạp `skills/ops-project-discovery` để quét và nhận diện cấu trúc repository (framework, modules, layers) qua LSP/CLI trước khi đi sâu vào code.
  2. *Bước 2 — Old Flow & Call Chain Tracing*: Nếu yêu cầu có yếu tố khảo sát luồng thực thi, nạp `skills/flow-old-flow-analysis` để dò vết call chain qua LSP (`find_references`, `callers`), lập bản đồ chuỗi gọi hàm thực tế.
  3. *Bước 3 — Solution Design & Spec Challenge*: Nếu yêu cầu có so sánh giải pháp hoặc đánh giá kiến trúc, nạp `skills/ops-solution-design` để bóc tách ưu/nhược điểm và lập ma trận đánh giá Trade-off; nếu yêu cầu là rà soát tài liệu BA/spec, đánh giá thuật toán/công thức hoặc khả thi mở rộng theo từng bước, nạp thêm `skills/flow-spec-review`.
  4. *Bước 4 — Chốt chặn Review 5 chiều (Risk & Defect Gate)*. Khi bài toán có yếu tố **phân tích rủi ro, soát lỗi hoặc đánh giá an toàn**, Agent BẮT BUỘC chuyển giao sang `skills/aiagent-review` (hoặc `skills/ops-code-review-checklist`). Thực hiện rà soát Read-Only 5 chiều đầy đủ (Kiến trúc, Hiệu năng, Bảo mật, Concurrency, Cú pháp) và xuất bảng xếp hạng lỗi từ 🔴 Critical $\rightarrow$ 🟢 Low. **TUYỆT ĐỐI CẤM nhận định cảm tính hoặc trả lời chay**.
  5. *Bước 5 — Kiểm chứng thực nghiệm (Empirical Verification Gate)*. Mọi nghi vấn lỗi xếp hạng High/Critical bắt buộc phải có testcase phản chứng (Proof-of-Concept Failing Test) được viết và chạy thực tế trên code thật của repository để kiểm chứng. **CẤM phỏng đoán dựa trên lý thuyết hay coi benchmark cũ là bằng chứng xác nhận**. Nếu không tái hiện được, phải hạ mức độ lỗi và ghi rõ bằng chứng.
  6. *Bước 6 — Kết luận tư vấn trực tiếp trong chat (Zero-Doc Footprint)*: Xuất toàn bộ kết luận tư vấn, bảng đối chiếu trade-off và khuyến nghị kiến trúc trực tiếp trong hội thoại chat. **Tuyệt đối không sinh file tài liệu hay kế hoạch ảo** vào repository của người dùng.

---

### ⚡ Làn Khẩn Cấp: FAST-TRACK / EXPRESS LANE (`skills/aiagent-fast`)
- **Dấu hiệu**: Task khẩn cấp, hotfix sự cố production/staging, micro-feature gấp, logic nhỏ cục bộ, prototype cần code ngay.
- **Kích hoạt**: Gọi `$aiagent:aiagent-fast <task>` trên Codex, `/aiagent:aiagent-fast <task>` trên Claude Code, hoặc `/aiagent-fast <task>` (hay gọi skill `aiagent-fast`) trên Antigravity.
- **Tài liệu đọc**: Mã nguồn trực tiếp tại điểm sửa và callers qua LSP.
- **Vòng đời thực thi**:
  1. *Scope & Guardrail Triage*: Cô lập 1-3 file mục tiêu. Nếu task chạm > 3 module hoặc đổi kiến trúc/DB lớn thì cảnh báo người dùng và đề xuất chuyển `aiagent-flow`.
  2. *Quick Blast Radius*: Quét nhanh callers/dependents qua LSP/Grep để bảo toàn invariants.
  3. *Surgical Code Edit*: Phẫu thuật mã nguồn chính xác, tuân thủ Clean Code & Flatten flow.
  4. *Local Verification & Chat Report*: Chạy test/build tại chỗ, báo cáo trực tiếp trong chat (Zero-Doc Footprint, không sinh file tài liệu trung gian).

---

### 🛡️ Ràng Buộc Kiểm Thử 2 Cổng (The Dual-Gate Testing Mandate — `skills/aiagent-test-crafting`)
**Nguyên tắc thép:** Cứ đụng đến sửa code là phải kiểm thử có phương pháp. Mọi nhánh có tác động mã nguồn (Nhánh 1, Nhánh 2, Nhánh 3, Nhánh 4, Fast-Track) BẮT BUỘC tuân thủ Kiến trúc Cổng Kép:
1. **Gate 1 — Cổng Đầu (Pre-Code Gate / Shift-Left Invariant Probing)**:
   - **Chế độ Phản xạ Thích ứng (Adaptive Latency Reflex)**:
     - *Nhánh 1, 2, 4 (Full-Scan Mode)*: Quét Bán Kính Vỡ Lan (Blast Radius qua LSP; fallback sang `Grep`/`rg` nếu môi trường không có LSP) và soi chiếu 6 chiều nghiệp vụ. Nếu còn điểm mờ, kích hoạt **Ambiguity Gate** đồng bộ với **Clarification & Ambiguity Synapse**: dừng lại và surface câu hỏi trực tiếp tới user qua `ask_question` / chat thay vì tự suy đoán. Thiết kế trước Ma Trận Test Case (BVA & SFDIPOT).
     - *Fast-Track / Hotfix (Rapid-Synapse Mode)*: Quét nhanh callers qua LSP (hoặc fallback `Grep`) trong ≤ 30s để bảo vệ API contract. Viết 1 test tái hiện lỗi (Red). Bỏ qua toàn bộ ma trận lý thuyết và giữ zero-doc footprint để tối ưu tốc độ.
2. **Gate 2 — Cổng Cuối (Pre-QC Gate / Black-Box Verification)**:
   - Triệt tiêu "AI Test Slop": Cấm assert mock gọi hàm nội bộ (`Received(1)`). Bắt buộc assert hộp đen thực chứng: State biến đổi của Entity, DB record thật, Outbox event phát ra, và tính toán toàn vẹn khi rollback exception.
   - Chạy thực thi 100% test suite tự động đạt kết quả PASS kèm evidence log.
   - **Khóa Ràng Buộc Hộp Đen Cơ Học (Mechanical Enforcement Gate)**: Khóa cứng tiến trình xuất bản sang `flow-test-guide-output` nếu thiếu dữ liệu thực chứng từ test runner thật.

---

## 4. Bảng Ma Trận Định Tuyến Nhanh (Quick Routing Matrix)

| Yêu cầu của người dùng | Nhánh | Cần BA / Spec? | Cần Plan Gate? | Output bàn giao chính |
|---|---|---|---|---|
| Thiết kế testcase & săn lỗi 2 cổng | **Test Crafting** | Không | Không | Pre-Code Matrix + Pre-QC Black-Box Verification |
| Task gấp, hotfix, micro-feature | **Fast-Track** | Không | Không | Surgical Code + Local Test PASS + Chat Report |
| Làm tính năng mới từ đầu | **Nhánh 1** | Có (Full Spec) | Có (Phased Plan) | Code + Tests + New Flow + Test Guide + Report |
| Thêm 1 field hoặc rule nhỏ | **Nhánh 2** | Delta Spec nhẹ | Không (Mini plan) | Delta Code + Regression Test + Updated Report |
| Sửa bug ném exception | **Nhánh 3** | Không | Không | Repro Test (Red $\rightarrow$ Green) + Surgical Patch |
| Tách class, tối ưu code sạch | **Nhánh 4** | Không | Không | Refactored Code + Test Safety Net |
| Review PR hoặc kiểm tra code | **Nhánh 5** | Không | Không | Báo cáo Review 5 chiều (Read-Only) |
| Tìm hiểu xem code chạy thế nào | **Nhánh 6** | Không | Không | Câu trả lời tư vấn kỹ thuật trong chat |
| Cài đặt Project Binding cho repo mới | **Tiện ích (`aiagent-setup`)** | Không | Không | Cấu hình Project Binding & kiểm tra quyền |
| Giải trình / onboard trực quan thành trang HTML/slide | **Tiện ích (`flow-onboard`)** | Không | Không | Trang giải trình một file HTML + báo lại nguồn |
| Viết lại văn bản tự nhiên, bớt giọng AI | **Tiện ích (`flow-humanizer`)** | Không | Không | Bản prose tự nhiên (không dùng cho code/format cứng) |
| Tạo mới hoặc cải tiến skill của plugin | **Tiện ích (`flow-skill-creator`)** | Không | Không | Skill mới đúng chuẩn cấu trúc `skills/<name>/SKILL.md` |

---

## 5. Bảng Quy Chuẩn Template Artifacts

| Loại Artifact | Template bắt buộc | Nhánh áp dụng |
|---|---|---|
| Brainstorming | `docs/brainstorms/template-brainstorm.md` | Nhánh 1 |
| Requirement Full Spec | `docs/requirements/template-requirement.md` | Nhánh 1 |
| Delta Spec (Thay đổi nhỏ) | `docs/requirements/template-delta-spec.md` | Nhánh 2 |
| Implementation Plan | `docs/plans/template-feature-plan.md` | Nhánh 1 |
| Old Flow Analysis | `docs/old_flows/template-old-flow.md` | Nhánh 1, 2, 6 |
| New Flow Documentation | `docs/new_flows/template-new-flow.md` | Nhánh 1, 2 |
| Test Guide & Evidence | `docs/Test/template-test-guide.md` | Nhánh 1 |
| Delivery Report | `docs/report/template-delivery-report.md` | Nhánh 1, 2, 4 |
| Bugfix RCA Note | `docs/report/template-bugfix-rca.md` | Nhánh 3 |
| Code Review Report | `docs/report/template-review-report.md` | Nhánh 5 |
| Risk & Open Decision | `docs/risks/template-risk.md` | Nhánh 1, 2 |

---

## 6. Nguyên Tắc Cốt Lõi Không Được Bỏ Qua

- **Không code khi chưa rõ nhánh**: Xác định rõ yêu cầu thuộc nhánh nào để áp dụng đúng mức độ thủ tục.
- **Khóa Goal Alignment (Chống Goal Drift)**: Đầu `flow-spec-review`, `flow-task-breakdown` và `flow-plan-output`, luôn đối chiếu `Goal` & `Done means` với prompt gốc của user. Nếu đang làm nối tiếp trong chat cũ thuộc tính năng/chủ đề khác hoặc có nguy cơ lệch mục tiêu (Goal Drift), DỪNG LẠI và đề xuất tách phiên chat / worktree mới thay vì làm lan sang tính năng khác.
- **Siết Verification Gate (Cấm báo xong suông)**: Mọi task sửa/viết code bắt buộc chạy lệnh build/test thực tế và đính kèm tên lệnh, số case pass/fail, exit code và tóm tắt log pass vào Gate 2 & Delivery Report (nếu thiếu test runner hoặc bị chặn môi trường thì ghi rõ lý do + lệnh build/smoke check đã chạy).
- **Discovery trước khi tạo mới**: Luôn tìm base class, helper, repository, mapper có sẵn trước khi viết mới.
- **Bảo vệ ranh giới Migration**: Không tự ý tạo hoặc chạy migration database nếu người dùng chưa yêu cầu rõ.
- **Unit Test có trọng tâm**: Áp dụng triết lý *Lean High-Leverage Testing* (3-5 test chất lượng, tư duy ngược).
- **Không tự ý chuyển mode**: Không tự ý gọi `EnterPlanMode` của harness; tương tác trực tiếp trong chat.
- **Giữ sạch attribution Git**: Tuyệt đối không thêm `Co-Authored-By` hay attribution trailer vào commit.

---

## Done when:
- Bản định tuyến yêu cầu được phân loại chính xác vào 1 trong 6 nhánh với ngữ cảnh và quy trình tương ứng.

## Next step:
- Tiến hành thực thi các bước của nhánh đã chọn theo hướng dẫn trong `WORKFLOW.md`.
