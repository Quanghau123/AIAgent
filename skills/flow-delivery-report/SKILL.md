---
name: flow-delivery-report
description: Chuẩn hóa báo cáo cuối phase/task trong `docs/report`. Load khi kết thúc phase/task, sau build/test, khi có blocker, hoặc khi user hỏi đã làm/chưa làm/cần gì để hoàn tất. Bắt buộc dùng template `docs/report/template-delivery-report.md`.
---

# Delivery Report

Skill này dùng để viết report rõ ràng và chi tiết cho từng task hoặc phase. Report nêu rõ nguồn dữ liệu, việc đã làm, kết quả test, phần còn thiếu, rủi ro và bước tiếp theo.

## Khi Bắt Buộc Dùng

- Kết thúc một task hoặc phase trong `WORKFLOW.md`.
- Trước khi chuyển sang phase tiếp theo.
- Build/test fail và cần ghi blocker.
- Có thay đổi behavior/API/schema/module/integration.
- User hỏi trạng thái đã làm/chưa làm/còn thiếu gì.

## Template Source Bắt Buộc

Trước khi tạo/cập nhật delivery report, phải đọc template:

```text
docs/report/template-delivery-report.md
```

Nếu repository đích chưa có file này, đọc fallback trực tiếp từ thư mục plugin: `../../docs/report/template-delivery-report.md` (hoặc `${CLAUDE_PLUGIN_ROOT}/docs/report/template-delivery-report.md`). Áp dụng bắt buộc cho cả Nhánh 1, Nhánh 2 (Delta) và Nhánh 4.
Không tự nghĩ format mới hay bản rút gọn. Copy khung 15 mục trong template, điền đủ section (kể cả `Reused Code Latent Issues` ở mục 10), giữ heading chính để skill khác tìm được dữ liệu.

## Nguồn Phải Đọc Trước Khi Report

Chỉ đọc các nguồn liên quan đến task/phase hiện tại để tiết kiệm token:

- File task breakdown của dự án (nếu task có TASK-ID và file tồn tại trong `docs/`).
- `docs/requirements/*.md` liên quan.
- `docs/plans/*.md` liên quan.
- `docs/risks/*.md` liên quan.
- `docs/Test/*.md` liên quan.
- `docs/new_flows/*.md` nếu flow đã được cập nhật.
- Code/file thay đổi liên quan.
- `git status --short` của repo đang làm nếu repo có Git.

Không bịa nguồn. Nếu chưa đọc hoặc không tìm thấy nguồn, ghi rõ `Chưa xác minh được nguồn`.

## Output Path Và Naming

```text
docs/report/<artifact-group-slug>-delivery-report-YYYY-MM-DD.md
```

Quy tắc:

- Dùng `kebab-case`, không dấu, không khoảng trắng.
- Lưu file trực tiếp dưới `docs/report/` theo cấu trúc phẳng để đồng bộ với toàn bộ hệ thống artifacts.
- `<artifact-group-slug>` là slug chung của chức năng, ví dụ `order-create`, phải trùng với BA/brainstorm/requirement/plan/test/new_flow liên quan.
- `YYYY-MM-DD` là ngày tạo/cập nhật report theo timezone hiện tại.
- Không đặt tên chung như `report.md`, `delivery.md`, `result.md`, và không tạo thêm file thiếu ngày kiểu `<slug>-delivery-report.md` song song với file có ngày.
- Nếu trong ngày đã có report cùng scope, cập nhật file đó thay vì tạo bản gần giống.
- Không ghi đè `docs/report/template-delivery-report.md`.

## Dữ Liệu Bắt Buộc Phải Có

Các section từ template phải được giữ lại. Nếu chưa có dữ liệu, ghi `N/A`, `Not run`, hoặc `Chưa xác minh` kèm lý do; không xoá section.

Bắt buộc làm rõ:

- Metadata, status, task/phase, repo/module, next step.
- Trạng thái tổng quan và kết luận hiện tại.
- Nguồn đã dùng và mức độ xác minh.
- Phạm vi task/phase, AC/expected outcome, in-scope/out-of-scope.
- Công việc đã hoàn thành, map theo task/AC và file/module đã đổi.
- Công việc chưa hoàn thành, lý do, điều kiện để hoàn tất.
- **Verification Gate — Build/Test Đã Chạy (Bắt buộc cho mọi task sửa/viết code):**
  - Tên lệnh build/test thực tế đã chạy (`Command`).
  - `Exit code` thực tế.
  - Số case `Pass / Fail / Skip` từ test runner.
  - Tóm tắt log pass thực tế (trích output terminal thật, đồng bộ từ Gate 2 của `aiagent-test-crafting`).
  - Nếu repo không có test runner hoặc bị chặn môi trường: ghi rõ **lý do chặn cụ thể** + **lệnh build / lint / smoke check thay thế đã chạy** (kèm exit code và output thật).
- Manual verification.
- Unit test/coverage note.
- Config/mock/stub/seed.
- Migration/schema note nếu liên quan.
- Rủi ro/ảnh hưởng hệ thống.
- Cảnh báo hàm/logic có sẵn đã tái sử dụng (Reused Code Latent Issues): nếu khi đọc để reuse phát hiện bug logic, side-effect ngầm, hoặc điểm rủi ro tiềm ẩn ở hàm cũ, bắt buộc báo cáo rõ `File / Method`, bản chất vấn đề, ảnh hưởng tới caller mới & cũ, cách đã tránh/giảm thiểu và khuyến nghị xử lý (hoặc ghi `Không phát hiện` nếu đã kiểm tra sạch).
- Artifact liên quan đã cập nhật.
- Git status hoặc lý do không chạy được.
- Retrospective & Agent Pitfalls (khi kết thúc epic/feature lớn hoặc bug khó): ghi rõ bài học rút ra từ chuỗi commit/lỗi lặp lại (nếu có) để cập nhật vào `AGENTS.md` / `learnings.md` của repo đích, tránh lặp lại ở sprint sau.
- Next steps cụ thể.

## Quy Tắc Chất Lượng (Siết Verification Gate — Anti-Verification Gap)

- **CẤM báo xong suông (No Verbal-Only Done):** Với mọi task có sửa/viết code, TUYỆT ĐỐI không ghi `Status: Done` và không kết luận hoàn thành khi chưa chạy lệnh build/test thực tế hoặc thiếu tóm tắt log pass (tên lệnh, số case pass/fail/skip, exit code) tại mục `6. Build/Test Đã Chạy`.
- **Ngoại lệ có kiểm soát (Không có test runner / Bị chặn môi trường):** Nếu repository không có test runner hoặc bị chặn môi trường, bắt buộc ghi rõ **lý do cụ thể** + **lệnh build/smoke check thay thế đã chạy** (kèm exit code và output thật); không được để trống hay tự gắn `Done` như thể đã pass test.
- Không ghi `Done` nếu còn hạng mục bắt buộc chưa làm, build/test chưa chạy, hoặc blocker chưa được nêu rõ.
- Không bịa test, rủi ro, nguồn, hoặc ảnh hưởng hệ thống. Nếu chưa kiểm chứng, ghi `Chưa xác minh`.
- Tách rõ `chưa làm do scope` và `chưa làm do blocker`.
- Nếu task có thay đổi schema, ghi rõ agent không tạo migration file; user cần tự chạy lệnh migration để sinh file.
- Nếu thiếu unit test, ghi vào mục chưa hoàn thành hoặc coverage note, không giấu trong ghi chú.
- Report phải đủ để người khác tiếp tục mà không đọc lại toàn bộ chat.
- Không bỏ section template vì section trống; dùng `N/A` có lý do.

## Checklist Trước Khi Lưu

- [ ] Đã đọc `docs/report/template-delivery-report.md`.
- [ ] Tên file đúng pattern `docs/report/<artifact-group-slug>-delivery-report-YYYY-MM-DD.md`.
- [ ] Không ghi đè template.
- [ ] Giữ đủ heading chính của template.
- [ ] Status không ghi `Done` nếu còn hạng mục bắt buộc chưa làm hoặc verify chưa rõ.
- [ ] **Verification Gate đạt:** với mọi task sửa/viết code, mục `6. Build/Test Đã Chạy` có đủ tên lệnh, exit code, số case pass/fail/skip và tóm tắt log pass thực tế (hoặc ghi rõ lý do không có test runner / bị chặn môi trường + lệnh build/smoke check đã chạy).
- [ ] Có nguồn đã đọc và nguồn chưa xác minh.
- [ ] Có mapping việc đã làm theo task/AC.
- [ ] Có việc chưa làm và điều kiện để hoàn tất.
- [ ] Có build/unit test/manual verification hoặc `Not run + lý do`.
- [ ] Có config/mock/stub/seed đã dùng hoặc `N/A`.
- [ ] Có migration/schema note nếu liên quan.
- [ ] Có rủi ro/ảnh hưởng hệ thống và cảnh báo vấn đề tiềm ẩn ở hàm tái sử dụng (nếu phát hiện) hoặc `N/A`/`Chưa xác minh`.
- [ ] Có artifact liên quan đã cập nhật hoặc lý do không cần.
- [ ] Có git status hoặc lý do không chạy được.
- [ ] Có next steps cụ thể.

---

## Done when:
- Báo cáo bàn giao được lưu tại `docs/report/<artifact-group-slug>-delivery-report-YYYY-MM-DD.md` tổng kết trung thực trạng thái mã nguồn, đính kèm đầy đủ bằng chứng Verification Gate (tên lệnh, số case pass/fail, exit code, tóm tắt log pass — hoặc lý do chặn + lệnh build/smoke check đã chạy) và các rủi ro vận hành.

## Next step:
- Hoàn tất nhiệm vụ, thông báo cho người dùng và chờ lệnh commit/push hoặc chuyển sang task tiếp theo.
