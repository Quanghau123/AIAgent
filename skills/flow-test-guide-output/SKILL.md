---
name: flow-test-guide-output
description: Chuẩn hóa tài liệu `docs/Test`. Load khi cần viết hoặc cập nhật test guide, manual verification, cấu hình test, seed/mock/stub, expected result và evidence cho từng phase. Bắt buộc dùng template `docs/Test/template-test-guide.md`.
---

# Test Guide Output

Skill này dùng để tạo/cập nhật test guide và test evidence đủ rõ để người khác verify lại task/phase mà không cần đọc toàn bộ chat.

> **Liên kết nơ-ron (Khóa Ràng Buộc Hộp Đen Cơ Học - Mechanical Enforcement Gate):** Skill này nhận đầu vào trực tiếp từ **Gate 2 (Pre-QC Gate)** của `skills/aiagent-test-crafting`. Toàn bộ bằng chứng thực thi hộp đen (Black-box assertions, State Entity, DB Record, Outbox Event) và evidence log từ test runner phải được tổng hợp vào đây để làm biên bản bàn giao nghiệm thu cho đội ngũ QC. **BẮT BUỘC:** Nếu thiếu dữ liệu thực chứng từ Gate 2, tiến trình xuất bản test guide bị khóa cưỡng bức để ngăn ngừa bàn giao dựa trên phỏng đoán.
> - **Ngoại lệ Ghi Nhận Blocker (Failure / Blocker Report Bypass):** Khi build hoặc test suite bị fail, tiến trình xuất bản ĐƯỢC PHÉP hoạt động để ghi nhận blocker. Tài liệu phải lưu rõ log lỗi, nguyên nhân gốc rễ và hướng dẫn khắc phục thủ công mà không bị khóa cơ học chặn.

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

Nếu repository đích chưa có file này, đọc fallback trực tiếp từ thư mục plugin: `../../docs/Test/template-test-guide.md` (hoặc `${CLAUDE_PLUGIN_ROOT}/docs/Test/template-test-guide.md`).
Không tự nghĩ format mới. Copy khung trong template, điền đủ section, giữ heading chính để report/new_flow đọc lại được.

## Output Path Và Naming

```text
docs/Test/<artifact-group-slug>-test-guide.md
```

Quy tắc:

- Dùng `kebab-case`, không dấu, không khoảng trắng.
- Lưu file trực tiếp dưới `docs/Test/` theo cấu trúc phẳng để đồng bộ với toàn bộ hệ thống artifacts.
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
- (Nếu có Live E2E) Môi trường cô lập qua env vars (DB clone, Redis prefix/group, broker local vs outer stub), ma trận Feature Flag (`true`/`false`), đối chiếu **3-Way Truth Check** (Output Stream/API + DB Commit + Server Log), Before/After baseline và xác nhận cleanup hậu kiểm (`git status -s` sạch).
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
- [ ] Tên file đúng pattern `docs/Test/<artifact-group-slug>-test-guide.md`.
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
- File hướng dẫn kiểm thử được lưu tại `docs/Test/<artifact-group-slug>-test-guide.md` với đầy đủ các bước kiểm chứng tự động và thủ công.

## Next step:
- Thực hiện kiểm chứng theo hướng dẫn và tiến hành lập báo cáo bàn giao qua `flow-delivery-report`.
