---
name: aiagent-fast
description: Quy trình Fast-Track (Code Nhanh) giải quyết task khẩn cấp, hotfix, micro-feature, rút gọn flow và zero-doc footprint nhưng vẫn giữ an toàn mã nguồn.
---

# AIAgent Fast-Track (Code Nhanh)

Skill chuyên trách xử lý các task khẩn cấp, hotfix, micro-feature hoặc chỉnh sửa logic ngắn mà không cần đi qua toàn bộ quy trình nhiều tầng tài liệu (BA, brainstorm, requirement, plan).

## Khi nào nên dùng

- **Sửa lỗi khẩn cấp (Hotfix)**: Lỗi xảy ra trên production hoặc staging cần vá ngay lập tức.
- **Tính năng nhỏ (Micro-feature)**: Thêm 1 field, bổ sung 1 endpoint đơn giản, cập nhật 1 mapper/validator.
- **Sửa logic cục bộ**: Điều chỉnh hằng số, thông báo lỗi, cấu hình hoặc sửa cú pháp.
- **Thử nghiệm nhanh (Prototype / POC)**: Kiểm chứng nhanh một ý tưởng mà không muốn sinh file tài liệu trung gian.

## Cách gọi

- **Trên Codex**: Gõ `$aiagent:aiagent-fast <yêu cầu>` hoặc tự nhiên `Code nhanh <yêu cầu>`.
- **Trên Claude Code**: Gõ `/aiagent:aiagent-fast <yêu cầu>` (hoặc dạng ngắn `/aiagent-fast <yêu cầu>`).
- **Trên Antigravity**: Gõ `/aiagent-fast <yêu cầu>` hoặc tự nhiên `Dùng aiagent-fast <yêu cầu>`.

---

## Giao thức 4 bước thực thi (Fast Protocol)

### Bước 1 — Scope & Guardrail Triage (Xác định mục tiêu & Ranh giới an toàn)
- Tiếp nhận yêu cầu từ người dùng và cô lập chính xác mục tiêu trong 1 lượt.
- **Guardrail an toàn**:
  - Nếu task chỉ chạm 1-3 file cục bộ $\rightarrow$ Tiếp tục thực thi ngay.
  - Nếu task chạm > 3 bounded context hoặc yêu cầu thay đổi kiến trúc/database lớn $\rightarrow$ Cảnh báo ngay trong chat: *"Task này có phạm vi lớn/chạm kiến trúc. Khuyến nghị dùng `$aiagent:aiagent-flow` để kiểm soát chặt chẽ. Bạn có muốn tiếp tục chế độ nhanh không?"*.
- **Quy ước Zero-Doc Footprint**: Mặc định **KHÔNG** tạo các file tài liệu trung gian (`docs/requirements/`, `docs/plans/`, `docs/Test/`). Mọi trao đổi và kết quả diễn ra trực tiếp trong hội thoại.

### Bước 2 — Quick Blast Radius & LSP Scan (Quét nhanh vùng ảnh hưởng)
- Sử dụng LSP (`find_references`, `callers`) hoặc Grep để quét nhanh các hàm đang gọi vào vị trí dự kiến thay đổi.
- Xác định các bất biến (invariants) bắt buộc phải bảo toàn:
  - Kiểu dữ liệu và hợp đồng API (API contracts).
  - Trạng thái DB và ràng buộc dữ liệu (DB constraints).
  - Không phá vỡ chữ ký hàm (signature) công khai đang có nhiều caller.
  - **Verify Before Reuse:** Nếu tái sử dụng hàm/helper có sẵn, đọc thân hàm để kiểm tra logic, side-effect và edge case — không gọi mù quáng theo tên hàm. Khi chạm `Infrastructure/Facades`/base class dùng chung, nạp `ops-facade-reuse`.
- **Rapid-Synapse Mode (`aiagent-test-crafting`)**: Viết đúng 1 failing test tái hiện lỗi (Red) trước khi sửa; không dựng ma trận 6 chiều, không tạo file trung gian. Xem `skills/aiagent-test-crafting/SKILL.md` mục 1.1.

### Bước 3 — Surgical Code Edit (Phẫu thuật mã nguồn chính xác)
- Thực hiện chỉnh sửa mã nguồn với diff tối thiểu (Surgical diff).
- Áp dụng nguyên tắc Clean Code và Flatten Code:
  - Tránh lồng ghép điều kiện hoặc `try-catch` nhiều tầng.
  - Không thêm dead code, không để lại comment TODO dang dở.
  - Tận dụng code có sẵn (helper, utility, extension) thay vì viết lặp.

### Bước 4 — Local Verification & Direct Chat Report (Xác minh tại chỗ & Báo cáo chat)
- Chạy ngay lệnh build, linter, hoặc unit test liên quan của module bị ảnh hưởng.
- Nếu test đỏ $\rightarrow$ Fix ngay tại chỗ hoặc khôi phục mã nguồn, tuyệt đối không bàn giao code lỗi.
- Nếu thay đổi chạm Worker/Stream/DB thật hoặc cần bằng chứng Before/After trên hạ tầng thật: dùng `infra-e2e-verification`; nếu phát sinh rủi ro cần theo dõi: ghi bằng `flow-risk`; không sinh `flow-delivery-report` trừ khi user yêu cầu (Zero-Doc).
- Báo cáo kết quả trực tiếp trong chat theo mẫu ngắn gọn:
  1. **Mục tiêu đã xong**: Tóm tắt 1 câu việc đã hoàn tất.
  2. **File đã phẫu thuật**: Danh sách file kèm diff chính.
  3. **Bằng chứng xác minh**: Output thực tế của lệnh test/build đã chạy (PASS).
  4. **Lưu ý / Rủi ro còn lại**: Khuyến nghị kiểm thử thêm (nếu có) và **báo cáo bắt buộc các bug/rủi ro tiềm ẩn** phát hiện trong những hàm/logic có sẵn đã tái sử dụng hoặc khảo sát (nêu `File/Method`, điều kiện lỗi, ảnh hưởng và đề xuất xử lý).

---

## Ví dụ nhanh

- **Yêu cầu:** *"Hotfix lỗi tính chiết khấu âm khi voucher lớn hơn tổng đơn ở `DiscountCalculator.cs`."*
- **Thực thi:** Cô lập 1 file + 1 test file $\rightarrow$ viết 1 test Red cho case `voucher > total` $\rightarrow$ vá `Math.Max(0, ...)` $\rightarrow$ chạy test xanh + báo cáo 4 mục ngay trong chat, không tạo file `docs/`.

## Done when:
- Mã nguồn đã được phẫu thuật chính xác, build và unit test liên quan vượt qua thành công, báo cáo kết quả đầy đủ trực tiếp trong chat mà không sinh rác tài liệu trung gian.

## Next step:
- Người dùng kiểm tra mã nguồn, chạy thử nghiệm trên môi trường runtime và quyết định commit/push.
