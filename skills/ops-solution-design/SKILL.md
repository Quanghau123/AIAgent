---
name: ops-solution-design
description: >
  Phân tích thiết kế trước khi code: impact, pattern hiện có, transaction, integration, infra-cache, background job, storage, search, retry/idempotency, trade-off và task breakdown. Load trước implement task phức tạp hoặc khi user hỏi chọn giải pháp.
---

# Solution Design

Skill này giúp chọn thiết kế trước khi code. Ưu tiên pattern hiện có của project; không tạo pattern mới nếu repo đã có convention ổn định.

## Khi Dùng

- Feature mới có nhiều module/layer hoặc nhiều dependency.
- Thay đổi ảnh hưởng database/API/event/cache/background job/integration.
- Cần chọn HTTP vs event/message queue, infra-cache, transaction, retry, idempotency, storage, search.
- User hỏi “nên thiết kế thế nào”, “phân tích trước”, “chia task”.

## Input Cần Có

- Requirement hoặc mô tả user đã đủ rõ.
- Discovery summary hoặc rule/convention liên quan.
- Code/pattern tương tự trong project.
- Ràng buộc về migration, backward compatibility, security, performance.

## Impact Checklist

Xác định ảnh hưởng tới:

- Module/service/class/function.
- Database/schema/migration/data backfill.
- API/consumer/contract/backward compatibility.
- Event/message/cache/background job/schedule.
- Permission/authentication/authorization/audit log.
- Observability/logging/metrics/error handling.
- Test/unit/integration/manual verification.
- Mapping/projection strategy, đặc biệt ProjectTo nếu project dùng AutoMapper cho list/search/query.

## Design Decision Checklist

Cân nhắc theo project pattern hiện có:

- Integration: HTTP, message queue, Redis stream, RabbitMQ/Kafka, domain event.
- Cache: memory/distributed/Redis, TTL, invalidation, infra-cache-aside.
- Background: Hangfire/Quartz/worker/hosted service.
- Storage: local/S3/MinIO/object storage abstraction.
- Search: SQL/full-text/search engine.
- Transaction: local transaction, distributed transaction, saga, outbox/inbox.
- Resilience: retry, idempotency, rate limit, circuit breaker.
- Pattern: DDD, CQRS, code-repository, unit of work, factory, builder, mediator, observer, decorator, strategy.

Nếu không chắc, nêu 2-3 phương án với ưu/nhược điểm và lý do chọn.

## Reuse Checklist

Trước khi đề xuất tạo mới, tìm:

- Module/service/base service tương tự.
- Repository/generic repository/dynamic CRUD.
- Shared component/base controller/base validator/base response.
- DTO/request/response/mapper profile/`ProjectTo` projection nếu project dùng AutoMapper.
- Middleware/filter/pipeline behavior.
- Utility/extension method/infrastructure wrapper.

Thứ tự: kế thừa pattern phù hợp -> reuse -> extend -> tạo mới.

## Persistent Output

Nếu design analysis cần lưu để plan/implement đọc lại, dùng `docs/brainstorms/template-brainstorm.md`, điền các section design/impact/reuse/task breakdown, và lưu theo `docs/brainstorms/<artifact-group-slug>-brainstorm.md`.

## Output Format

```text
Design Summary
- Requirement hiểu được:
- Impact:
- Existing pattern/code reuse:
- Phương án:
- Quyết định chọn:
- Trade-off/risk:
- Task breakdown theo phase nhỏ khi có nhiều rule/logic/query/API/side effect:
- Skill kỹ thuật cần đọc tiếp:
```

## Không Làm

- Không implement trong bước design nếu user chỉ yêu cầu phân tích.
- Không chọn công nghệ/pattern mới khi project đã có pattern đáp ứng tốt.
- Không bỏ qua backward compatibility hoặc migration impact.

## Done when:

- Phân tích thiết kế, impact và phương án được làm rõ hoặc lưu vào brainstorm/design summary.

## Next step:

- Chuyển sang `plan-output`, `flow-task-breakdown` hoặc implement sau khi user duyệt.


