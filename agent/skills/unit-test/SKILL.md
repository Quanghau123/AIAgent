---
---

name: unit-test
description: Hướng dẫn chọn và chạy verification test nhỏ nhất cho thay đổi service/policy/business rule/validation/repository query/idempotency/state transition. Dùng khi cần xác minh thay đổi nghiệp vụ nhanh với targeted tests, smoke tests, fixture-based scenarios, và tránh chạy full test suite trừ khi workflow yêu cầu.

---

# Unit Test

Skill này giúp xác minh thay đổi nghiệp vụ bằng test nhỏ nhất có giá trị, không mặc định chạy toàn bộ suite.

## Mục tiêu

- Giảm thời gian xác minh cho AI agent.
- Giữ độ tin cậy bằng test đúng phạm vi thay đổi.
- Ưu tiên tín hiệu nhanh trước, mở rộng sau khi cần.

## Khi dùng

- Thay đổi service/policy/business rule.
- Thay đổi validation có branch logic.
- Idempotency, retry, state transition, permission/ownership.
- Repository/query/filter/search quan trọng.
- Fix bug có thể tái hiện bằng test.
- Trước khi report phase done.

## Khi không cần full unit test

- Nếu thay đổi chỉ ảnh hưởng 1 luồng nhỏ.
- Nếu lint/typecheck/build + targeted test đã đủ.
- Nếu repo có smoke/scenario/contract test phù hợp hơn unit test.

## Quy tắc chọn test

- Chọn test theo phạm vi diff nhỏ nhất.
- Ưu tiên test service/policy thuần nếu có thể mock boundary.
- Với flow CRUD/API, ưu tiên smoke/scenario/contract test hơn hàng loạt unit test vụn.
- Với query EF phức tạp, dùng provider test/convention sẵn có của repo.
- Không test controller nếu logic nằm ở service, trừ khi đổi binding/authorization/route contract.
- Không assert implementation detail không quan trọng.

## Test case tối thiểu

Mỗi rule mới nên có:

- Happy path.
- Một negative path.
- Idempotency/concurrency path nếu có side effect hoặc retry.
- Boundary path nếu liên quan date/time/count/status/permission/ownership.

## Mock/Stub boundaries

Mock các boundary ngoài scope:

- repository wrapper / DbContext nếu test service thuần
- current user/context
- clock/time provider
- downstream service bus / HTTP client
- file storage/cache/Redis/MQTT/background job client

Không mock phần đang cần kiểm tra behavior chính.

## Quy trình chạy nhanh

1. Chạy lint/typecheck/build nếu rẻ và bắt lỗi sớm.
2. Chạy test nhỏ nhất liên quan tới diff.
3. Nếu cần, chạy smoke/scenario test với fixture cố định.
4. Chỉ mở rộng sang full suite khi targeted test chưa đủ tín hiệu hoặc workflow yêu cầu.

## Output bắt buộc

- Nêu test/command đã chọn.
- Nêu lý do chọn.
- Nêu kết quả.
- Nêu blocker nếu có.

## Naming

- Tên test mô tả behavior: `Method_WhenCondition_ShouldExpectedResult`.
- Theo convention test framework/assertion hiện có của repo.
- Không thêm thư viện test mới nếu không cần.

---
