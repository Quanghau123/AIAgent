# WORKFLOW - Dynamic Multi-Branch Delivery

File này mô tả quy trình thực thi và bàn giao chuẩn cho từng nhánh công việc trong hệ thống AIAgent. Định tuyến tổng thể nằm ở `FLOW.md`.

---

## 1. Nguyên Tắc Cốt Lõi

- **Đúng Nhánh — Đúng Quy Trình**: Không áp đặt quy trình thác nước cồng kềnh cho các lỗi nhỏ hay các bài toán khảo sát.
- **Khóa Goal Alignment (Chống Goal Drift)**: Đầu `flow-spec-review`, `flow-task-breakdown` và `flow-plan-output`, đối chiếu `Goal` & `Done means` với prompt gốc của user; nếu ngữ cảnh chat cũ thuộc tính năng/chủ đề khác thì dừng và đề xuất tách phiên/worktree mới.
- **Siết Verification Gate (Chống báo xong suông)**: Mọi task sửa/viết code phải chạy lệnh build/test thực tế và đính kèm tên lệnh, số case pass/fail, exit code và tóm tắt log pass vào Gate 2 (`aiagent-test-crafting`) & `flow-delivery-report` (nếu thiếu test runner hoặc bị chặn môi trường thì ghi rõ lý do + lệnh build/smoke check đã chạy).
- **Không Code Khi Chưa Hiểu Vùng Chạm**: Luôn khảo sát pattern có sẵn, phân tích rủi ro và xác định bất biến nghiệp vụ trước khi sửa đổi.
- **Phẫu Thuật Tối Thiểu Khi Sửa Lỗi**: Chỉ chạm đúng dòng code gây lỗi, không tự ý refactor lan man sang các module xung quanh.
- **An Toàn Tuyệt Đối Khi Review**: Nhánh Review Code hoạt động ở chế độ Read-Only, không tự ý sửa đổi mã nguồn.

---

## 2. Quy Trình Thực Thi Chi Tiết Cho 6 Nhánh

### 🌿 Nhánh 1: Quy Trình Phát Triển Tính Năng Mới (New Feature)

Áp dụng cho các tính năng mới hoàn toàn, module mới hoặc thay đổi lớn trong hệ thống:

```text
[Nhận yêu cầu]
      │
      ▼
1. BA Elicitation & Gap Check (Interview-First Mode — Clarification & Ambiguity Synapse):
   - Đọc tài liệu (shard tuần tự nếu > 250 dòng), rà đủ 7 dimensions; Turn 1 của ba-analyst KHÔNG tự ghi file
     (trừ khi user bypass), trả về 3-5 câu hỏi ưu tiên để main assistant hỏi user qua ask_question / chat.
      │
      ▼
2. Cross-Functional Spec Review (flow-spec-review): BA–Dev–QC phản biện công thức/thuật toán/hiệu năng,
   gắn mục "Vấn đề cần làm rõ và thảo luận" cuối từng bước và surface trực tiếp OPEN (BLOCKING) lên chat / ask_question.
   Còn OPEN (BLOCKING) → DỪNG (bỏ qua nếu nghiệp vụ đơn giản: Adaptive Scope).
      │
      ▼
3. Mechanical Clarification Gate: Kiểm per-phase metadata của target phase ## Phase [N] (**Clarification Rounds:** >= 1 hoặc Bypassed by user,
   **Spec Review:** != Has OPEN (BLOCKING); không dùng giá trị Phase 1 cho Phase 2+). Thiếu hoặc bằng 0 không bypass → CHẶN lên plan, hỏi user trước.
      │
      ▼
4. Solution Design (ADR): Chọn pattern (Outbox, Cache, Lock) và lập ma trận trade-off (ops-solution-design).
      │
      ▼
5. Database Design Baseline: Thiết kế bảng, quan hệ, khóa chính/ngoại, index và computed data.
      │
      ▼
6. Full Spec: Đặc tả yêu cầu hoàn chỉnh tại docs/requirements/<slug>-requirement.md (kèm header Clarification Rounds & Spec Review).
      │
      ▼
7. Phased Plan & Gate (plan-agent): Chia nhỏ phase tại docs/plans/<slug>-plan.md (Phase 1 là DB, có Pre-Implementation Gate). DỪNG CHỜ USER DUYỆT.
      │
      ▼
8. TDD / Implementation (Full Execution Autonomy sau khi duyệt Plan): Gate 1 (aiagent-test-crafting, Ambiguity Gate đồng bộ Clarification Synapse)
   trước khi code; viết code kèm 3-5 unit test (code-unit-test); Gate 2 trước khi báo hoàn tất.
      │
      ▼
9. Delivery Artifacts: Cập nhật docs/new_flows, docs/Test và docs/report (kèm Retrospective/Pitfalls nếu xong epic).
```

---

### 🌿 Nhánh 2: Quy Trình Mở Rộng / Thêm Tính Năng Nhỏ (Enhancement / Delta)

Áp dụng khi bổ sung field, thêm rule hoặc mở rộng trên module đã chạy ổn định:

```text
[Nhận yêu cầu mở rộng]
      │
      ▼
1. Blast Radius Scan: Quét LSP/Grep tìm tất cả các vị trí đang gọi module hiện tại.
      │
      ▼
2. Ambiguity Check / Clarification Gate (Interview-First): Ngay sau Blast Radius Scan, nếu edge cases, validation rules
   hoặc tác động nghiệp vụ còn mờ, BẮT BUỘC dừng hỏi rõ user qua ask_question / chat trước khi chốt Delta Spec / Mini Plan.
      │
      ▼
3. Delta Spec: Chỉ mô tả phần thay đổi (Trước đây -> Bây giờ) và các bất biến cần giữ.
      │
      ▼
4. Mini Plan: Kế hoạch nhanh gồm 1-2 bước thực thi cụ thể.
      │
      ▼
5. Implement & Regression Test: Gate 1 (aiagent-test-crafting) trước khi sửa; sửa code, thêm unit test cho case mới, chạy lại test cũ; Gate 2 trước khi báo hoàn tất.
      │
      ▼
6. Sync Report: Cập nhật ngắn gọn docs/new_flows và docs/report.
```

---

### 🌿 Nhánh 3: Quy Trình Sửa Lỗi Tinh Gọn (Bugfix / Defect Repair)

Áp dụng khi sửa bug, crash ứng dụng hoặc xử lý exception:

```text
[Nhận thông tin lỗi / Exception]
      │
      ▼
1. Repro (Tái hiện lỗi) — Gate 1 dạng Rapid-Synapse của aiagent-test-crafting (quét nhanh callers):
   - Viết 1 bài Unit Test bị FAIL (Red) mô phỏng đúng dữ liệu đầu vào gây lỗi.
   - Hoặc cô lập log trace và stack trace cụ thể.
      │
      ▼
2. Root Cause Analysis (RCA):
   - Xác định chính xác dòng code gây lỗi và giải thích tại sao lỗi xảy ra.
      │
      ▼
3. Surgical Patch:
   - Vá lỗi tối thiểu, chỉ sửa đúng điểm gãy nghiệp vụ.
   - Tuyệt đối không tiện tay refactor các class xung quanh.
      │
      ▼
4. Regression Verify:
   - Chạy lại bài test trước đó: Kết quả phải chuyển từ RED sang GREEN.
   - Chạy test suite của module để chứng minh không gây lỗi hồi quy.
      │
      ▼
5. Báo Cáo 3 Dòng (RCA Note):
   - Lỗi gì -> Nguyên nhân ở đâu -> Đã vá thế nào (Ghi vào docs/report hoặc chat).
```

---

### 🌿 Nhánh 4: Quy Trình Tái Cấu Trúc / Nợ Kỹ Thuật (Refactoring)

Áp dụng khi dọn dẹp mã nguồn, tách class hoặc tối ưu Clean Architecture:

```text
[Nhận yêu cầu Refactor]
      │
      ▼
1. Test Safety Net Check (Gate 1 của aiagent-test-crafting):
   - Kiểm tra xem module đã có Unit Test bọc hành vi hiện tại chưa.
   - Nếu chưa có test, BẮT BUỘC viết unit test bao bọc trước khi refactor.
      │
      ▼
2. Step-by-Step Refactoring:
   - Thay đổi cấu trúc code từng bước nhỏ (tách interface, chuyển folder, DI).
   - Cam kết giữ nguyên 100% logic đầu ra và API contract bên ngoài.
      │
      ▼
3. Zero-Regression Audit:
   - Chạy toàn bộ test suite để bảo đảm kết quả xanh 100%.
   - Kiểm tra diff để xác nhận không bị rò rỉ thay đổi hành vi ngoài ý muốn.
```

---

### 🌿 Nhánh 5: Quy Trình Review Code & Audit (Code Review)

Áp dụng khi user yêu cầu review PR, audit diff hoặc kiểm tra chất lượng:

```text
[Nhận diff / PR / Branch cần review]
      │
      ▼
1. Diff Intake: Xác định phạm vi thay đổi (git diff, PR files).
      │
      ▼
2. 5-Dimension Audit:
   - Tính đúng đắn (Correctness & Logic Invariants)
   - Hiệu năng & Cơ sở dữ liệu (N+1, AsNoTracking, Index)
   - Bất đồng bộ & Tài nguyên (Sync-over-Async, CancellationToken)
   - Bảo mật & Dữ liệu nhạy cảm (SQL Injection, PII Masking)
   - Kiến trúc & Ranh giới (The Dependency Rule, Bounded Context)
      │
      ▼
3. Severity Ranking & Before/After Fix:
   - Phân loại: Critical -> High -> Medium -> Low/Nit.
   - Đưa ra code sửa Before vs After trực quan cho từng lỗi.
      │
      ▼
4. Verdict Gate:
   - Kết luận Pass, Pass with notes hoặc Needs changes.
   - CHẾ ĐỘ READ-ONLY: Không tự ý sửa code nếu user chưa duyệt.
```

---

### 🌿 Nhánh 6: Quy Trình Khảo Sát / Nghiên Cứu (Exploration / Spike)

Áp dụng khi trả lời câu hỏi, khảo sát tính khả thi hoặc tư vấn kiến trúc:

```text
[Nhận câu hỏi kỹ thuật / Khảo sát]
      │
      ▼
1. Codebase Discovery:
   - Dùng LSP và Grep khảo sát thực tế trong codebase.
      │
      ▼
2. Architecture Evaluation:
   - Đánh giá tính khả thi, lập ma trận ưu/nhược điểm (Trade-off).
      │
      ▼
3. Trả Kết Quả Trực Tiếp Trong Chat:
   - Không sinh file tài liệu ảo hay kế hoạch thừa thãi.
```

---

## 3. Tiêu Chí Hoàn Thành (Definition of Done) Theo Nhánh

- **Nhánh 1 (New Feature)**: Đầy đủ Code, 3-5 Unit Tests, New Flow, Test Guide và Delivery Report.
- **Nhánh 2 (Enhancement)**: Code mở rộng, Unit Test case mới, test cũ pass 100%, Delivery Report ngắn gọn.
- **Nhánh 3 (Bugfix)**: Unit Test Red chuyển sang Green, mã nguồn được vá tối thiểu, có 3-line RCA note.
- **Nhánh 4 (Refactor)**: Code sạch hơn, toàn bộ test suite pass 100%, không đổi behavior.
- **Nhánh 5 (Code Review)**: Báo cáo review đa chiều có phân loại severity và code sửa đề xuất (Read-only).
- **Nhánh 6 (Exploration)**: Bản phân tích kỹ thuật hoặc câu trả lời tư vấn hoàn chỉnh trong chat.

---

## 4. Quy Tắc Sinh Migration An Toàn

- AI Agent không bao giờ tự tạo hoặc tự chạy migration database.
- Khi thay đổi schema, Agent chỉ sửa file cấu hình C# (Entity, Fluent API).
- Agent ghi rõ lệnh migration trong báo cáo để người dùng tự chạy.

---

## Done when:
- Mọi yêu cầu được thực thi theo đúng quy trình của nhánh tương ứng và đạt đầy đủ tiêu chí Definition of Done.

## Next step:
- Handoff kết quả cho người dùng hoặc chuyển sang task tiếp theo.
