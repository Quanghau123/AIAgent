# Agent Package Structure

`agent/` là bộ skill, rule và agent definitions dùng để hỗ trợ Codex làm việc trong repo.

## Cấu Trúc Chuẩn

```text
agent/
  skills/               # source of truth duy nhất cho project-level skills
  shared/
    agents/             # agent definitions dùng chung
    rules/              # routing/architecture/coding rules dùng chung
```

Artifact bền vững nằm ở root `docs/`. Agent định nghĩa ở `agent/shared/agents/`. Skill ở `agent/skills/`.

## Quy Tắc

- Không tạo mirror skill trong `agent/shared` hoặc `.codex`.
- Khi sửa skill, chỉ sửa `agent/skills/<skill-name>/SKILL.md`.
- `agent/shared/rules/skills-routing.md` chỉ index và route đến `agent/skills`.
- `.codex/` đã xoá. Không dùng `.codex/` làm nguồn instruction.
- Không giữ adapter riêng cho tool không dùng trong workflow hiện tại.

## Load Tiết Kiệm Token

- Đọc `AGENTS.md`, `FLOW.md`, và `agent/shared/rules/skills-routing.md` trước.
- Chỉ load skill/docs liên quan đến request hiện tại.
- Không quét toàn bộ `docs` hoặc `agent/skills` nếu không cần.


## User Prompt Guide

- docs/PROMPT_GUIDE.md là hướng dẫn cho người dùng viết prompt đúng flow AIAgent. Không load mặc định; chỉ dùng khi user hỏi cách viết prompt hoặc request quá mơ hồ.
