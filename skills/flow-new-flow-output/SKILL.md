---
name: flow-new-flow-output
description: Chuẩn hóa tài liệu `docs/new_flows`. Load sau khi implement hoặc thay đổi behavior/end-to-end flow để ghi flow mới đúng template `docs/new_flows/template-new-flow.md`, có thể đọc độc lập và tái sử dụng làm old flow input sau này.
---

# New Flow Output

Skill này dùng để viết flow mới như một tài liệu vận hành độc lập. Người đọc phải hiểu flow chạy thế nào mà không cần đọc code hoặc tưởng tượng lại call chain.

## Khi Bắt Buộc Dùng

- Thêm endpoint, service flow, background job, integration, state machine hoặc business process mới.
- Tách module làm thay đổi cách request đi qua hệ thống.
- Sửa rule nghiệp vụ ảnh hưởng đến user/API/downstream.
- Hoàn thành một phase trong `WORKFLOW.md` có behavior/end-to-end flow thay đổi.
- Flow này có khả năng sau này trở thành input cho `old-flow-analysis`, debug, migrate hoặc handoff.

## Template Source Bắt Buộc

Trước khi tạo/cập nhật new flow, phải đọc template:

```text
docs/new_flows/template-new-flow.md
```

Không tự nghĩ format mới. Copy khung trong template, điền đủ section, giữ heading chính để skill khác tìm được dữ liệu.

## Output Path Và Naming

```text
docs/new_flows/<PROJECT_KEY>/<artifact-group-slug>-new-flow.md
```

Quy tắc:

- Dùng `kebab-case`, không dấu, không khoảng trắng.
- Bắt buộc xác định `PROJECT_KEY` trước khi tạo/cập nhật file. Dùng một mã scope do repository hiện tại quy định.
- `PROJECT_KEY` chỉ được dùng làm tên thư mục con an toàn: không chứa `..`, `/`, `\`, dấu cách, path tuyệt đối hoặc ký tự control.
- Nếu chưa xác định được `PROJECT_KEY`, phải dừng và hỏi user; không tạo file trực tiếp dưới `docs/new_flows/`.
- Nếu thư mục `docs/new_flows/<PROJECT_KEY>/` chưa tồn tại, tạo thư mục đó trước rồi mới lưu file.
- `<artifact-group-slug>` là slug chung của chức năng, ví dụ `media-owner-create`, phải trùng với BA/brainstorm/requirement/plan/test/report liên quan.
- `<flow-name>` là hành vi/flow cụ thể.
- Không đặt tên chung như `new-flow.md`, `flow.md`, `result.md`.
- Nếu đã có file cùng flow, cập nhật file đó thay vì tạo bản gần giống.
- Không ghi đè `docs/new_flows/template-new-flow.md`.

## Dữ Liệu Bắt Buộc Phải Có

Các section từ template phải được giữ lại. Nếu chưa có dữ liệu, ghi `N/A`, `Not run`, hoặc `Chưa xác minh` kèm lý do; không xoá section.

Bắt buộc làm rõ:

- Metadata, status, scope và nguồn chính.
- Mục đích/phạm vi, actor, trigger, input/output.
- Source files: requirement/plan/controller/service/entity/validation/mapping/test/report nếu có.
- Flow từng bước và sequence text.
- Rule nghiệp vụ và nơi enforce.
- State transition hoặc `N/A`.
- Data read/write và mapping/projection, gồm `ProjectTo` nếu project dùng AutoMapper convention.
- Integration/idempotency/retry hoặc `N/A`.
- Config/dependency.
- Test coverage/manual verify.
- Migration/schema note nếu liên quan.
- Open items/giới hạn.

## Quy Tắc Chất Lượng

- Viết theo flow thật trong code, không viết lại requirement chung chung.
- Mỗi bước flow phải có actor/component cụ thể.
- Phải nêu rõ data đọc/ghi và state transition nếu có trạng thái.
- Nếu có sync/integration, ghi idempotency, retry, failure behavior và stub/mock mode.
- Nếu flow thay đổi schema, ghi rõ agent không tạo migration file; user tự sinh migration.
- Không giấu phần chưa làm; đưa vào `Open items`.
- Không bỏ section template vì section trống; dùng `N/A` có lý do.

## Checklist Trước Khi Lưu

- [ ] Đã đọc `docs/new_flows/template-new-flow.md`.
- [ ] Đã xác định và validate `PROJECT_KEY`.
- [ ] Tên file đúng pattern `docs/new_flows/<PROJECT_KEY>/<artifact-group-slug>-new-flow.md`.
- [ ] Không ghi đè template.
- [ ] Giữ đủ heading chính của template.
- [ ] Có nguồn/file liên quan và trạng thái xác minh.
- [ ] Có actor, entrypoint, permission/input/output.
- [ ] Có flow từng bước và sequence text.
- [ ] Có rule nghiệp vụ và nơi enforce.
- [ ] Có state transition hoặc `N/A`.
- [ ] Có data read/write và mapping/projection.
- [ ] Có integration/idempotency/retry hoặc `N/A`.
- [ ] Có config/dependency hoặc `N/A`.
- [ ] Có test coverage/manual verify hoặc `Not run + lý do`.
- [ ] Có migration/schema note nếu liên quan.
- [ ] Có open items hoặc `N/A`.

---

## Done when:
- File luồng mới được lưu chuẩn xác tại `docs/new_flows/<PROJECT_KEY>/<artifact-group-slug>-new-flow.md` phản ánh trung thực hành vi sau khi cập nhật mã nguồn.

## Next step:
- Chuyển sang `flow-test-guide-output` để chuẩn bị hướng dẫn kiểm thử hoặc `flow-delivery-report` để lập báo cáo bàn giao.
