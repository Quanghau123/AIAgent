---
name: ops-code-review-checklist
description: "Review code đã tạo/sửa theo checklist senior: requirement, convention, architecture, database, performance, security, tests, docs, migration, hardcode/secret. Load khi user yêu cầu review hoặc trước khi báo Done cho task code không-trivial."
---

# Code Review Checklist

Skill này dùng để tự review hoặc review code thay đổi. Không sửa code trong bước review thuần trừ khi user yêu cầu fix luôn.

Nếu diff chạm API/service/validator/exception, phải kiểm tra thêm `skills/ops-message-convention/SKILL.md` để bắt lỗi message/wrapper sai cấu trúc.

## Khi Dùng

- User yêu cầu review code, audit, kiểm tra convention hoặc quality.
- Sau implement task không-trivial trước khi báo Done.
- Trước khi cập nhật delivery report hoặc handoff phase.

## Review Checklist

### Requirement Và Scope

- Đúng requirement đã hiểu.
- Nếu có user clarification sau plan, requirement/plan/test/report đã sync và không còn stale decision cũ.
- Không thay đổi ngoài phạm vi.
- Không phá backward compatibility nếu chưa được chấp nhận.
- Impact database/API/service/cache/background job/event/module đã được xét.

### Convention Và Architecture

- Đúng folder/namespace/naming/layer/module boundary.
- Đúng response/error/message/exception/logging convention.
- Controller action mới nằm đúng boundary, XML doc/attribute không bị lệch gây warning.
- Đúng DI/service lifetime/base class/helper/extension/mapping/validation convention.
- Không business logic hoặc query trực tiếp trong controller nếu project có service layer.
- Không tạo pattern/helper mới khi project đã có pattern/helper tương tự.
- Nếu project dùng AutoMapper, list/search/query DTO dùng `ProjectTo<TResponse>` hoặc projection convention, không load full entity rồi map in-memory nếu không có lý do rõ.

### Code Quality

- SOLID, DRY, KISS, YAGNI.
- Không duplicate/dead code/god class/long method/deep nesting.
- Không magic number/string nếu thiếu giải thích.
- Async/cancellation token phù hợp với convention repo.
- Exception handling rõ, không nuốt lỗi âm thầm.
- Logging đủ context nhưng không lộ secret/PII.

### Database Và Performance

- Không N+1 query, full table scan ngoài ý muốn, include dư, tracking dư.
- Có projection/`ProjectTo`/filter/pagination/sorting đúng cách theo convention repo.
- Index/transaction/lock/deadlock risk đã cân nhắc.
- Không query lặp không cần thiết.
- Không async blocking, allocation/string concat/loop lồng nhau bất hợp lý.
- Cache/invalidation được cân nhắc nếu workload phù hợp.

### Security

- Kiểm tra SQL injection, XSS, CSRF nếu liên quan.
- Authentication/authorization/permission đúng boundary.
- Không mass assignment ở input binding.
- Input validation/output encoding phù hợp.
- Không hardcode secret, connection string, token, credential.
- Audit log/rate limit được cân nhắc nếu là action nhạy cảm/public API.

### Test, Docs, Delivery

- Unit test focused cho business rule/service policy mới nếu repo có test pattern.
- Manual verification rõ với API/integration/runtime.
- API mới reuse logic API cũ có compare old-vs-new hoặc lý do không cần compare.
- Migration note có nếu schema/entity/ORM config đổi.
- `docs/new_flows`, `docs/Test`, `docs/report` cập nhật khi behavior thay đổi.
- Build/test đã chạy hoặc blocker được ghi rõ.

## Output Format

```text
Review Result
- Verdict: Pass / Pass with notes / Needs changes
- Findings:
  - [Severity] Vấn đề + file/vị trí + đề xuất
- Tests/verify:
- Migration/docs/report notes:
- Suggested next action:
```

Severity gợi ý: Critical, High, Medium, Low, Nit.

## Không Làm

- Không báo “Done” nếu còn Critical/High chưa xử lý hoặc chưa được user chấp nhận.
- Không tự sửa ngoài scope review nếu user chỉ yêu cầu review.
- Không yêu cầu test không tồn tại trong repo nếu repo không có test setup; ghi manual verification thay thế.
