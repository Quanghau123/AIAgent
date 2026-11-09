---
name: ops-project-discovery
description: Đọc và tóm tắt rule/convention/architecture của repo trước khi code. Load khi user yêu cầu hiểu project, chuẩn bị implement task không-trivial, onboarding repo mới, hoặc cần kiểm tra rule xung đột trước khi sửa code.
---

# Project Discovery

Skill này dùng để hiểu hệ thống và rule trước khi code. Không sửa code khi đang chạy discovery, trừ khi user đã yêu cầu implement rõ và discovery là một bước trong workflow.

## Khi Dùng

- Bắt đầu task code không-trivial trong repo chưa quen.
- User yêu cầu đọc rule, hiểu project, hiểu convention hoặc architecture.
- User đưa rule mới cần merge với rule cũ.
- Trước khi tạo module mới hoặc thay đổi flow lớn.

## Input Cần Tìm

Chỉ đọc theo scope, không quét cả repo nếu không cần:

- Entrypoint: `AGENTS.md`, `FLOW.md`, `CODEX.md`, `WORKFLOW.md`.
- Project docs liên quan trong docs/.
- BA docs: đọc `docs/ba/README.md`, sau đó đọc file BA liên quan trong `docs/ba/` theo module/domain/action hoặc artifact-group-slug nếu task cần nghiệp vụ.
- Rule/coding/architecture docs nếu tồn tại.
- Module/service/controller/entity/test tương tự với task.
- Shared library, base class, generic component, utility, extension method, middleware/filter/pipeline behavior liên quan.

## Checklist Discovery

Xác định và ghi ngắn gọn:

- Project/domain context liên quan task.
- Architecture/layer/module boundary.
- Coding convention: naming, folder, namespace, DI, async, cancellation token.
- Data convention: entity/model, code-repository/query, transaction, migration rule.
- API convention: route, request/response, error/message, permission.
- Mapping/validation/logging/test/report convention.
- Existing pattern/component có thể reuse hoặc extend.
- Rule mới từ user và conflict nếu có.

## Xử Lý Rule Conflict

Nếu rule mới xung đột rule cũ, không tự quyết định. Báo theo format:

```text
Rule cũ: ...
Rule mới: ...
Xung đột: ...
Đề xuất: ...
Cần user xác nhận: Có/Không
```

## Persistent Output

Nếu discovery cần lưu thành artifact để plan/implement đọc lại, dùng `docs/brainstorms/template-brainstorm.md` và lưu theo `docs/brainstorms/<artifact-group-slug>-brainstorm.md`.

## Output Ngắn Gọn

```text
Discovery Summary
- Scope đã đọc:
- Rule/convention áp dụng:
- Pattern/code có sẵn nên reuse:
- Risk/conflict/open question:
- Skill tiếp theo nên dùng:
```

## Không Làm

- Không tạo file/code mới trong bước discovery thuần.
- Không tự suy luận requirement nghiệp vụ khi docs thiếu.
- Không đọc toàn bộ `docs/` hoặc `skills/` nếu đã đủ scope.
