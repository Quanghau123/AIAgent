# Risk Template

## File Naming

Mọi artifact liên quan cùng một chức năng phải dùng chung `artifact-group-slug` ở đầu tên file. Xem `docs/ARTIFACT_NAMING.md`.

```text
docs/risks/<PROJECT_KEY>/<artifact-group-slug>-risk.md
```

---
# <Risk / Issue title>

**Date:** <YYYY-MM-DD>  
**Artifact group slug:** <artifact-group-slug>  
**Status:** Open | In Review | Mitigated | Accepted | Closed  
**Owner:** <Tên người/agent/team chịu trách nhiệm | Unassigned>  
**Severity:** Low | Medium | High | Critical  
**Area:** <Module/Feature/Architecture/Data/API/Security/Performance/etc.>  
**Related requirement:** <path/link | N/A>  
**Related plan:** <path/link | N/A>  
**Related ticket:** <ticket/link | N/A>

---

## 1. Context

Mô tả bối cảnh phát hiện risk/issue.

Nên trả lời:

- Risk này xuất hiện trong flow nào?
- Điều kiện nào làm phát sinh risk?
- Rule hiện tại đang thiếu gì?
- Tại sao đây là vấn đề cần ghi nhận?
- Có ví dụ cụ thể không?

Ví dụ format:

```text
Flow <tên flow> hiện chưa kiểm tra <điều kiện/ràng buộc>.
Khi <input/config/state>, hệ thống có thể <hành vi không mong muốn>.
Ví dụ: <ví dụ cụ thể>.
```
