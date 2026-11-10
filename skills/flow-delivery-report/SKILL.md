---
name: flow-delivery-report
description: Chuẩn hóa báo cáo cuối phase/task trong `docs/report`. Load khi kết thúc phase/task, sau build/test, khi có blocker, hoặc khi user hỏi đã làm/chưa làm/cần gì để hoàn tất. Bắt buộc dùng template `docs/report/template-delivery-report.md`.
---

# Delivery Report

Skill này dùng để viết report đủ chi tiết để người khác biết task/phase nào đã hoàn thành, dựa trên nguồn nào, đã làm việc gì, test ra sao, còn thiếu gì, rủi ro gì và bước tiếp theo là gì.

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

Không tự nghĩ format mới. Copy khung trong template, điền đủ section, giữ heading chính để skill khác tìm được dữ liệu.

## Nguồn Phải Đọc Trước Khi Report

Chỉ đọc các nguồn liên quan đến task/phase hiện tại để tiết kiệm token:

- `docs/04-backend-task-breakdown.md` nếu task có TASK-ID và file tồn tại.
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
docs/report/<PROJECT_KEY>/<artifact-group-slug>-delivery-report-YYYY-MM-DD.md
```

Quy tắc:

- Dùng `kebab-case`, không dấu, không khoảng trắng.
- Bắt buộc xác định `PROJECT_KEY` trước khi tạo/cập nhật file. Dùng một mã scope do repository hiện tại quy định.
- `PROJECT_KEY` chỉ được dùng làm tên thư mục con an toàn: không chứa `..`, `/`, `\`, dấu cách, path tuyệt đối hoặc ký tự control.
- Nếu chưa xác định được `PROJECT_KEY`, phải dừng và hỏi user; không tạo file trực tiếp dưới `docs/report/`.
- Nếu thư mục `docs/report/<PROJECT_KEY>/` chưa tồn tại, tạo thư mục đó trước rồi mới lưu file.
- `<artifact-group-slug>` là slug chung của chức năng, ví dụ `media-owner-create`, phải trùng với BA/brainstorm/requirement/plan/test/new_flow liên quan.
- `YYYY-MM-DD` là ngày tạo/cập nhật report theo timezone hiện tại.
- Không đặt tên chung như `report.md`, `delivery.md`, `result.md`.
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
- Build/test command, result, evidence hoặc lý do chưa chạy.
- Manual verification.
- Unit test/coverage note.
- Config/mock/stub/seed.
- Migration/schema note nếu liên quan.
- Rủi ro/ảnh hưởng hệ thống.
- Artifact liên quan đã cập nhật.
- Git status hoặc lý do không chạy được.
- Next steps cụ thể.

## Quy Tắc Chất Lượng

- Không ghi `Done` nếu còn hạng mục bắt buộc chưa làm, build/test chưa chạy, hoặc blocker chưa được nêu rõ.
- Không bịa test, rủi ro, nguồn, hoặc ảnh hưởng hệ thống. Nếu chưa kiểm chứng, ghi `Chưa xác minh`.
- Tách rõ `chưa làm do scope` và `chưa làm do blocker`.
- Nếu task có thay đổi schema, ghi rõ agent không tạo migration file; user cần tự chạy lệnh migration để sinh file.
- Nếu thiếu unit test, ghi vào mục chưa hoàn thành hoặc coverage note, không giấu trong ghi chú.
- Report phải đủ để người khác tiếp tục mà không đọc lại toàn bộ chat.
- Không bỏ section template vì section trống; dùng `N/A` có lý do.

## Checklist Trước Khi Lưu

- [ ] Đã đọc `docs/report/template-delivery-report.md`.
- [ ] Đã xác định và validate `PROJECT_KEY`.
- [ ] Tên file đúng pattern `docs/report/<PROJECT_KEY>/<artifact-group-slug>-delivery-report-YYYY-MM-DD.md`.
- [ ] Không ghi đè template.
- [ ] Giữ đủ heading chính của template.
- [ ] Status không ghi `Done` nếu còn hạng mục bắt buộc chưa làm hoặc verify chưa rõ.
- [ ] Có nguồn đã đọc và nguồn chưa xác minh.
- [ ] Có mapping việc đã làm theo task/AC.
- [ ] Có việc chưa làm và điều kiện để hoàn tất.
- [ ] Có build/unit test/manual verification hoặc `Not run + lý do`.
- [ ] Có config/mock/stub/seed đã dùng hoặc `N/A`.
- [ ] Có migration/schema note nếu liên quan.
- [ ] Có rủi ro/ảnh hưởng hệ thống hoặc `N/A`/`Chưa xác minh`.
- [ ] Có artifact liên quan đã cập nhật hoặc lý do không cần.
- [ ] Có git status hoặc lý do không chạy được.
- [ ] Có next steps cụ thể.

---

## Done when:
- Báo cáo bàn giao được lưu tại `docs/report/<PROJECT_KEY>/<artifact-group-slug>-delivery-report-YYYY-MM-DD.md` tổng kết trung thực trạng thái mã nguồn, kết quả build/test và các rủi ro vận hành.

## Next step:
- Hoàn tất nhiệm vụ, thông báo cho người dùng và chờ lệnh commit/push hoặc chuyển sang task tiếp theo.
