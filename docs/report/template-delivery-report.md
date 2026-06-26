# Delivery Report Template

> Copy file này khi tạo report mới. Không sửa trực tiếp template trừ khi muốn đổi chuẩn cho toàn bộ AIAgent.

## File Naming

Mọi artifact liên quan cùng một chức năng phải dùng chung `artifact-group-slug` ở đầu tên file. Xem `docs/ARTIFACT_NAMING.md`.

```text
docs/report/<artifact-group-slug>-delivery-report-YYYY-MM-DD.md
```

Ví dụ: `docs/report/media-owner-create-delivery-report-2026-06-26.md`.

---

# Báo Cáo Giao Việc: <Scope> - YYYY-MM-DD

## Metadata

- **File:** `docs/report/<artifact-group-slug>-delivery-report-YYYY-MM-DD.md`
- **Artifact group slug:** `<artifact-group-slug>`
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

## 9. Migration / Schema Note

- **Có đổi schema/entity/ORM config không:** `<Có/Không>`
- **Migration file do agent tạo:** `Không`
- **User cần tự chạy migration:** `<command hoặc N/A>`
- **Verify phụ thuộc migration:** `<Có/Không + chi tiết>`

## 10. Rủi Ro Và Ảnh Hưởng Hệ Thống

| Rủi ro/ảnh hưởng | Khu vực bị ảnh hưởng | Mức độ | Bằng chứng | Cách giảm thiểu |
|---|---|---|---|---|
| `<risk hoặc N/A>` | `<module/API/job/downstream>` | `<Low/Medium/High>` | `<nguồn/code/test hoặc Chưa xác minh>` | `<mitigation>` |

## 11. Artifact Liên Quan Đã Cập Nhật

| Artifact | Path | Trạng thái | Ghi chú |
|---|---|---|---|
| BA | `<docs/ba/... hoặc N/A>` | `<Updated/Not needed/Missing>` | `<ghi chú>` |
| Brainstorm | `<docs/brainstorms/... hoặc N/A>` | `<Updated/Not needed/Missing>` | `<ghi chú>` |
| Requirement | `<docs/requirements/... hoặc N/A>` | `<Updated/Not needed/Missing>` | `<ghi chú>` |
| Plan | `<docs/plans/... hoặc N/A>` | `<Updated/Not needed/Missing>` | `<ghi chú>` |
| Test guide | `<docs/Test/... hoặc N/A>` | `<Updated/Not needed/Missing>` | `<ghi chú>` |
| New flow | `<docs/new_flows/... hoặc N/A>` | `<Updated/Not needed/Missing>` | `<ghi chú>` |

## 12. Git Status Tóm Tắt

```text
<git status --short liên quan hoặc "Không chạy được: <lý do>">
```

## 13. Kết Luận Và Bước Tiếp Theo

1. `<next step cụ thể>`
2. `<next step cụ thể hoặc N/A>`

## 14. Checklist Trước Khi Lưu

- [ ] Tên file đúng `docs/report/<artifact-group-slug>-delivery-report-YYYY-MM-DD.md`.
- [ ] Dùng cùng `artifact-group-slug` với BA/brainstorm/requirement/plan/test/new_flow liên quan.
- [ ] Status không ghi `Done` nếu còn hạng mục bắt buộc chưa làm hoặc verify chưa rõ.
- [ ] Có next steps cụ thể.
