---
name: flow-test-guide-output
description: Chuẩn hóa tài liệu `docs/Test`. Load khi cần viết hoặc cập nhật test guide, manual verification, cấu hình test, seed/mock/stub, expected result và evidence cho từng phase. Bắt buộc dùng template `docs/Test/template-test-guide.md`.
---

# Test Guide Output

Skill này dùng để tạo/cập nhật test guide và test evidence đủ rõ để người khác verify lại task/phase mà không cần đọc toàn bộ chat.

## Khi Bắt Buộc Dùng

- Sau khi implement task/phase có behavior, API, service, query, validation, state transition hoặc integration thay đổi.
- Trước khi chuyển phase nếu phase cần verify riêng.
- Khi build/test fail và cần ghi blocker test.
- Khi task có schema/migration note cần user tự verify.
- Khi user hỏi cách test, evidence hoặc trạng thái verify.

## Template Source Bắt Buộc

Trước khi tạo/cập nhật test guide, phải đọc template:

```text
docs/Test/template-test-guide.md
```

Không tự nghĩ format mới. Copy khung trong template, điền đủ section, giữ heading chính để report/new_flow đọc lại được.

## Output Path Và Naming

```text
docs/Test/<PROJECT_KEY>/<artifact-group-slug>-test-guide.md
```

Quy tắc:

- Dùng `kebab-case`, không dấu, không khoảng trắng.
- Bắt buộc xác định `PROJECT_KEY` trước khi tạo/cập nhật file theo convention của repository hiện tại.
- `PROJECT_KEY` chỉ được dùng làm tên thư mục con an toàn: không chứa `..`, `/`, `\`, dấu cách, path tuyệt đối hoặc ký tự control.
- Nếu chưa xác định được `PROJECT_KEY`, phải dừng và hỏi user; không tạo file trực tiếp dưới `docs/Test/`.
- Nếu thư mục `docs/Test/<PROJECT_KEY>/` chưa tồn tại, tạo thư mục đó trước rồi mới lưu file.
- `<artifact-group-slug>` là slug chung của chức năng, ví dụ `media-owner-create`, phải trùng với BA/brainstorm/requirement/plan/new_flow/report liên quan.
- Không thêm phase/action khác vào tên nếu đã có trong `artifact-group-slug`; chỉ thêm suffix khi thật sự cần phân biệt nhiều test guide trong cùng group.
- Không đặt tên chung như `test.md`, `result.md`, `guide.md`.
- Nếu đã có test guide cùng scope, cập nhật file đó thay vì tạo bản gần giống.
- Không ghi đè `docs/Test/template-test-guide.md`.

## Dữ Liệu Bắt Buộc

Giữ đủ section template. Nếu chưa có dữ liệu, ghi `N/A`, `Not run`, hoặc `Chưa xác minh` kèm lý do.

Bắt buộc làm rõ:

- Link BA/requirement/plan/new_flow liên quan nếu có.
- Mục tiêu verify, AC và business rules cần cover.
- Preconditions/environment.
- Seed/mock/stub/test account.
- Automated tests đã chạy hoặc lý do chưa chạy.
- Manual test cases với expected/actual/status/evidence.
- API/contract, DB/state, mapping/projection, permission/security nếu liên quan.
- Integration/background/retry nếu liên quan.
- Migration/schema note nếu liên quan.
- Commands đã chạy, result summary, open issues/follow-up.

## Quy Tắc Chất Lượng

- Không ghi Pass nếu chưa có actual result/evidence hoặc lý do rõ.
- Không bịa command/test/evidence.
- Nếu không chạy test được, ghi rõ blocker và cách user có thể verify thủ công.
- Nếu thiếu unit test cho business rule mới, ghi rõ trong coverage/open issues.
- Nếu dùng mock/stub, nêu giới hạn của kết quả verify.
- Nếu schema đổi, ghi rõ agent không tạo migration file và user cần tự chạy migration.

## Checklist Trước Khi Lưu

- [ ] Đã đọc `docs/Test/template-test-guide.md`.
- [ ] Đã xác định và validate `PROJECT_KEY`.
- [ ] Tên file đúng pattern `docs/Test/<PROJECT_KEY>/<artifact-group-slug>-test-guide.md`.
- [ ] Không ghi đè template.
- [ ] Giữ đủ heading chính của template.
- [ ] Có BA/requirement/plan/new flow liên quan hoặc `N/A`.
- [ ] Có AC/BR cần verify.
- [ ] Có seed/mock/stub/test account hoặc `N/A`.
- [ ] Có automated/manual/API/DB/mapping/security/integration verify theo scope.
- [ ] Có migration/schema note nếu liên quan.
- [ ] Có commands/result summary/open issues.

---

## Done when:
- File hướng dẫn kiểm thử được lưu tại `docs/Test/<PROJECT_KEY>/<artifact-group-slug>-test-guide-YYYY-MM-DD.md` với đầy đủ các bước kiểm chứng tự động và thủ công.

## Next step:
- Thực hiện kiểm chứng theo hướng dẫn và tiến hành lập báo cáo bàn giao qua `flow-delivery-report`.
