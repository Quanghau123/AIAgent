# Delivery Report Template

> Copy file này khi tạo report mới. Không sửa trực tiếp template trừ khi muốn đổi chuẩn cho toàn bộ AIAgent.

## File Naming

```text
docs/report/<project-or-feature>-delivery-report-YYYY-MM-DD.md
```

Quy tắc tên file:

- Dùng `kebab-case`, không dấu, không khoảng trắng.
- `<project-or-feature>` là slug scope/module/task chính.
- `YYYY-MM-DD` là ngày tạo/cập nhật report theo timezone hiện tại.
- Nếu trong ngày đã có report cùng scope, cập nhật file đó thay vì tạo file gần giống.

---

# Báo Cáo Giao Việc: <Scope> - YYYY-MM-DD

## Metadata

- **File:** `docs/report/<project-or-feature>-delivery-report-YYYY-MM-DD.md`
- **Ngày tạo:** `YYYY-MM-DD`
- **Ngày cập nhật:** `YYYY-MM-DD`
- **Status:** `<Done / Partial / Blocked>`
- **Task/phase:** `<TASK-ID, phase number, hoặc tên scope>`
- **Repo/module:** `<repo/module>`
- **Người đọc nên tiếp tục từ:** `<next file/next step>`

## 1. Trạng Thái Tổng Quan

- **Mục tiêu:** `<mục tiêu task/phase>`
- **Kết quả hiện tại:** `<Done/Partial/Blocked + giải thích ngắn>`
- **Phần quan trọng đã xong:** `<summary>`
- **Phần còn thiếu/blocker:** `<summary hoặc N/A>`
- **Khuyến nghị bước tiếp theo:** `<next action>`

## 2. Nguồn Đã Dùng

| Nguồn | Vai trò | Đã đọc/xác minh | Ghi chú |
|---|---|---|---|
| `<path>` | `<requirement/plan/risk/test/new_flow/code>` | `<Có/Không/Lý do>` | `<ghi chú>` |

## 3. Phạm Vi Task/Phase

- **Mục tiêu:** `<goal>`
- **Acceptance criteria / expected outcome:** `<AC/outcome>`
- **Trong scope:** `<included>`
- **Ngoài scope:** `<excluded>`
- **Assumption đã dùng:** `<assumption hoặc N/A>`

## 4. Công Việc Đã Hoàn Thành

| Hạng mục | Task/AC liên quan | File/module đã đổi | Verify riêng | Ghi chú |
|---|---|---|---|---|
| `<việc đã làm>` | `<TASK-ID/AC hoặc N/A>` | `<path/module>` | `<Pass/Fail/Not run>` | `<ghi chú>` |

## 5. Công Việc Chưa Hoàn Thành

| Hạng mục còn thiếu | Lý do | Cần bổ sung gì để hoàn tất | Ai/điều kiện phụ thuộc | Mức độ |
|---|---|---|---|---|
| `<việc chưa làm hoặc N/A>` | `<blocker/scope/time/dependency>` | `<thông tin/code/test/config cần thêm>` | `<owner/dependency hoặc N/A>` | `<Low/Medium/High>` |

## 6. Build/Test Đã Chạy

| Command | Kết quả | Evidence/lỗi chính | Ghi chú |
|---|---|---|---|
| `<command hoặc Not run>` | `<Pass/Fail/Not run>` | `<output chính hoặc N/A>` | `<mock/stub/env/lý do chưa chạy>` |

## 7. Manual Verification

| Test case | Bước đã chạy | Kết quả | Evidence | Còn thiếu |
|---|---|---|---|---|
| `<TC hoặc N/A>` | `<tóm tắt bước>` | `<Pass/Fail/Not run>` | `<HTTP/DB/log/screenshot/N/A>` | `<N/A hoặc việc cần làm>` |

## 8. Unit Test / Coverage Note

- **Unit test thêm/sửa:** `<path hoặc N/A>`
- **Business rule đã cover:** `<rule hoặc N/A>`
- **Logic chưa cover:** `<logic + lý do>`
- **Lý do không thêm test nếu không có:** `<N/A hoặc lý do>`

## 9. Cấu Hình / Mock / Stub / Seed Đã Dùng

- **Config file/env:** `<path:key hoặc N/A>`
- **Stub/mock:** `<mô tả hoặc N/A>`
- **Seed data:** `<mô tả hoặc N/A>`
- **Giới hạn của cách test này:** `<limitation hoặc N/A>`

## 10. Migration / Schema Note

- **Có đổi schema/entity/ORM config không:** `<Có/Không>`
- **Migration file do agent tạo:** `Không`
- **User cần tự chạy migration:** `<command hoặc N/A>`
- **Verify phụ thuộc migration:** `<Có/Không + chi tiết>`

## 11. Rủi Ro Và Ảnh Hưởng Hệ Thống

| Rủi ro/ảnh hưởng | Khu vực bị ảnh hưởng | Mức độ | Bằng chứng | Cách giảm thiểu |
|---|---|---|---|---|
| `<risk hoặc N/A>` | `<module/API/job/downstream>` | `<Low/Medium/High>` | `<nguồn/code/test hoặc Chưa xác minh>` | `<mitigation>` |

## 12. Artifact Liên Quan Đã Cập Nhật

| Artifact | Path | Trạng thái | Ghi chú |
|---|---|---|---|
| Requirement | `<docs/requirements/... hoặc N/A>` | `<Updated/Not needed/Missing>` | `<ghi chú>` |
| Plan | `<docs/plans/... hoặc N/A>` | `<Updated/Not needed/Missing>` | `<ghi chú>` |
| New flow | `<docs/new_flows/... hoặc N/A>` | `<Updated/Not needed/Missing>` | `<ghi chú>` |
| Test guide | `<docs/Test/... hoặc N/A>` | `<Updated/Not needed/Missing>` | `<ghi chú>` |
| Risk | `<docs/risks/... hoặc N/A>` | `<Updated/Not needed/Missing>` | `<ghi chú>` |

## 13. Git Status Tóm Tắt

```text
<git status --short liên quan hoặc "Không chạy được: <lý do>">
```

## 14. Kết Luận Và Bước Tiếp Theo

1. `<next step cụ thể>`
2. `<next step cụ thể hoặc N/A>`
3. `<next step cụ thể hoặc N/A>`

## 15. Checklist Trước Khi Lưu

- [ ] Tên file đúng `docs/report/<project-or-feature>-delivery-report-YYYY-MM-DD.md`.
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
