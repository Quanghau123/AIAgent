---
description: Nhạc trưởng thiết kế kiểm thử 2 cổng (Dual-Gate Testing) & Săn lỗi nghiệp vụ (Business Omission Hunter), quét vỡ lan và nghiệm thu thực chứng.
argument-hint: [mô tả tính năng, luồng sửa code hoặc mã nguồn cần thiết kế testcase]
---

Kích hoạt quy trình kiểm thử 2 cổng và săn lỗi nghiệp vụ theo `skills/aiagent-test-crafting/SKILL.md`.
Yêu cầu: $ARGUMENTS

Tuân thủ kiến trúc kiểm thử Cổng Kép:
1. Gate 1 — Cổng Đầu (Pre-Code Gate):
   - Quét Bán Kính Vỡ Lan (Blast Radius & Call Chain: direct callers, background consumers, DB constraints, cache).
   - Bộ Lọc Bắt Bệnh Nghiệp Vụ 6 Chiều (Core Invariants, State Machine Matrix, Multi-Actor, Limits/Currency, Saga Compensation, Pre-Code Ambiguity Gate).
   - Cổng Thảo Luận Nghiệp Vụ: Bắt buộc nêu các câu hỏi bỏ ngỏ và chốt quy tắc với User/PO trước khi code.
   - Thiết kế trước Ma Trận Test Case (Unit, Integration, E2E) áp dụng BVA & SFDIPOT.
2. Gate 2 — Cổng Cuối (Pre-QC Gate):
   - Triệt tiêu AI Test Slop: Cấm assert mock nội bộ vô nghĩa, bắt buộc assert Hộp Đen (State Entity, DB Record, Outbox Event, Atomic Rollback).
   - Xác minh Lũy đẳng (Idempotency) & Kháng lỗi đồng thời (Concurrency).
   - Xuất bản QC Handoff Checklist kèm evidence log thực thi sang `docs/Test/<slug>-test-guide.md`.
