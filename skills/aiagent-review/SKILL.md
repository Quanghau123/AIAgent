---
name: aiagent-review
description: Khởi chạy review mã nguồn 5 chiều ở chế độ Read-Only an toàn (Kiến trúc, Hiệu năng, Bảo mật, Độc lập luồng, Cú pháp).
---

# AIAgent Code Review

Skill rà soát chất lượng mã nguồn 5 chiều toàn diện ở chế độ Read-Only.

## Cách sử dụng

- **Trên Codex**: Gõ `$aiagent:aiagent-review [phạm vi]` hoặc `Chạy aiagent review trên git diff`.
- **Trên Claude Code**: Gõ `/aiagent:aiagent-review [phạm vi]` (hoặc dạng ngắn `/aiagent-review [phạm vi]`).
- **Trên Antigravity**: Gõ `/aiagent-review [phạm vi]` hoặc `Dùng skill aiagent-review trên git diff`.

## Quy trình rà soát

1. Quét git diff hiện tại hoặc commit chỉ định (chế độ Read-Only, không sửa code).
2. Đối soát qua 5 chiều kỹ thuật theo `skills/ops-code-review-checklist/SKILL.md`:
   - **Kiến trúc & Layering**: Dependency direction, không rò rỉ abstraction, module boundaries.
   - **Hiệu năng**: N+1 query, tracking dư thừa, boxing/unboxing, khóa tranh chấp lâu.
   - **Bảo mật**: Hardcoded secret, SQL Injection, thiếu xác thực/ủy quyền, IDOR, rò rỉ PII.
   - **Concurrency & Luồng**: Race condition, Atomic CAS, TTL lock phân tán, deadlock.
   - **Cú pháp & Clean Code**: Flat code, triệt tiêu try-catch & if-else lồng nhau.
   - **Claims & Deletion Check** (kiểm tra chéo diff):
     - *Claims Check*: Đối chiếu mô tả PR/commit/report với code thật (nếu ghi "đã thêm validation/test/lock" mà diff không có $\rightarrow$ gắn nhãn `High/Medium`).
     - *Deletion Check*: Soi mọi dòng `-` trong diff xem có xóa nhầm guard, authorization check, audit log hoặc fallback cũ khi refactor không.
3. Xuất báo cáo xếp hạng mức độ nghiêm trọng từ 🔴 Critical $\rightarrow$ 🟠 High $\rightarrow$ 🟡 Medium $\rightarrow$ 🟢 Low/Nit kèm Before/After code fix.
4. **Vòng Lặp Phản Hồi Hai Chiều & Ràng Buộc Kiểm Chứng Thực Nghiệm (Bidirectional Neural Synapse Loop & Empirical PoC Verification)**:
   - Khi phát hiện nghi vấn lỗi `Critical` hoặc `High` (nghi vấn logic/concurrency/IDOR/data corruption), hệ thống kích hoạt `aiagent-test-crafting`.
   - **ĐIỀU LUẬT BẮT BUỘC (MANDATORY EMPIRICAL PROOF)**:
     - Agent BẮT BUỘC phải viết và chạy thử trực tiếp 1 testcase phản chứng (Proof-of-Concept Failing Test) trên mã nguồn thật của repository.
     - **CẤM phán đoán cảm tính, CẤM chỉ đề xuất testcase trên giấy, và CẤM coi benchmark/kết quả cũ là bằng chứng xác nhận**.
     - Nếu testcase phản chứng chạy thật và FAIL $\rightarrow$ Xác nhận lỗi là thật, giữ nguyên xếp hạng Critical/High kèm bằng chứng log thực thi.
     - Nếu testcase không thể tái hiện lỗi (chạy PASS) hoặc không chứng minh được $\rightarrow$ Phải hạ xếp hạng (xuống Medium/Low/Note), nêu rõ kết quả kiểm chứng để tránh false positive.
     - **Nguyên tắc bảo toàn môi trường Read-Only (Read-Only Isolation Guardrail)**:
       - Khi review trên nhánh chỉ-đọc (PR review, audit branch): PoC test phải chạy trong scratchpad/worktree cô lập hoặc hoàn tác ngay sau khi chạy. TUYỆT ĐỐI không commit hoặc để lại file test rác trên nhánh review.
       - Nếu thiếu test runner hoặc SDK để chạy cô lập: Đính kèm mã nguồn testcase PoC và phân tích luồng gãy trong báo cáo để người dùng tự kiểm chứng.

## Ví dụ phát hiện & PoC

- **Nghi vấn High:** Hàm trừ tồn kho đọc-rồi-ghi không có lock/CAS dễ gây Lost Update khi 2 request chạy song song.
- **PoC thực chứng:** Tạo test cô lập chạy 2 tác vụ đồng thời (`Expected: 0, Actual: 1` $\rightarrow$ FAIL, xác nhận High), báo cáo Before/After fix bằng SQL Atomic CAS rồi hoàn tác file test tạm giữ `git status` sạch.

## Done when:
- Toàn bộ working diff hoặc phạm vi commit chỉ định đã được kiểm duyệt qua 5 chiều và có báo cáo xếp hạng.
- 100% các nghi vấn lỗi Critical/High đều có kết quả chạy PoC testcase thực chứng trên code thật.

## Next step:
- Người dùng duyệt báo cáo hoặc chuyển sang nhánh Bugfix/Refactor nếu có phát hiện Critical đã được kiểm chứng.
