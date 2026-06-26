---
name: skill-creator
description: >
  Tạo mới hoặc cải thiện skill (SKILL.md) cho project. Dùng khi user muốn tạo skill mới,
  hỏi kiểu "làm sao để Codex luôn làm X", nhận ra đang lặp lại cùng một nhóm hướng dẫn,
  hoặc muốn tối ưu/cải thiện skill hiện có. Cũng trigger khi user nói "new skill",
  "add skill", "update skill", "skill is not working well", hoặc "skill needs improvement".
---

# Tạo mới hoặc cải thiện skill

Hướng dẫn toàn bộ quy trình tạo skill mới hoặc tối ưu skill hiện có — từ thu thập ví dụ,
thiết kế cấu trúc, viết SKILL.md, đến cài vào đúng vị trí.

Áp dụng cho project dùng: .NET 8+, MediatR, EF Core, FluentValidation, AutoMapper.

---

## MODE A — Tạo skill mới

### Bước 1 — Kiểm tra trùng lặp

Trước khi tạo mới, kiểm tra các skill đang có:

```bash
ls skills/ 2>/dev/null
ls $CODEX_HOME/skills/ 2>/dev/null
```

If a similar skill already exists → ask the user whether to update the existing
one instead of creating a new one. Switch to Mode B if so.

### Step 2 — Gather concrete examples

DO NOT start writing the skill yet. Ask the user at least these three questions:

- "What would you say to trigger this skill?"
- "What should the output look like? Show me an example."
- "Are there cases where this skill should NOT activate?"

Wait for answers before continuing.

### Step 3 — Determine scope

Based on the examples collected, classify where the skill belongs:

**User-level** (`$CODEX_HOME/skills/`) when:
- Useful across all .NET projects
- Related to personal workflow (review, planning, debugging, scaffolding)

**Project-level** (`skills/`) when:
- Contains domain knowledge specific to this codebase
- References specific modules, entities, or conventions of this project

### Step 4 — Read learnings.md

```bash
cat learnings.md 2>/dev/null | head -60
```

Find patterns or mistakes related to the new skill's topic. Embed relevant
lessons directly into the skill content to prevent repeating past errors.

### Step 5 — Design the directory structure

Simple skill (instructions only):
```
skill-name/
└── SKILL.md
```

Skill with repetitive logic (needs a script):
```
skill-name/
├── SKILL.md
└── scripts/
    └── helper.py or helper.sh
```

Skill that needs reference documentation:
```
skill-name/
├── SKILL.md
└── references/
    └── conventions.md
```

Rule: only add `scripts/` or `references/` when genuinely needed.
Do not create complex structures for simple skills.

### Step 6 — Write SKILL.md

Use the template in `skills/skill-creator/skill-template.md` as a starting point.

**Rules for writing the description (most important):**
- Must include explicit trigger phrases
- Write it "pushy" — Codex must know when to use it without the user
  naming the skill explicitly
- Under 100 words, but specific enough to distinguish from other skills
- Viết ngôi thứ ba: "Skill này nên được dùng khi..." thay vì "Hãy dùng skill này khi..."

**Rules for writing the body:**
- Các bước phải cụ thể và làm được ngay — tránh hướng dẫn chung chung
- Include bash commands where applicable
- Add .NET-specific notes where relevant (see section below)
- Reference `learnings.md` findings from Step 4

### Step 7 — Create files

For **project-level** skills, create under `skills/`:

```bash
mkdir -p skills/skill-name
# Write SKILL.md content into skills/skill-name/SKILL.md
```

For **user-level** skills, create under `$CODEX_HOME/skills/`:

```bash
mkdir -p $CODEX_HOME/skills/skill-name
# Write SKILL.md content into $CODEX_HOME/skills/skill-name/SKILL.md
```

### Step 7b — Register in skills-routing.md (project-level only)

After creating a project-level skill, append one line to `agent/shared/rules/skills-routing.md`
under the `## Danh sách Skills hiện có` section:

```
- `skills/skill-name/SKILL.md` — <one-line description of when to use it>
```

Do this automatically — do not ask the user to do it manually.

### Step 8 — Verify

After creation, confirm the file is correct:

```bash
cat skills/skill-name/SKILL.md | head -15
grep "skill-name" agent/shared/rules/skills-routing.md
```

Then ask the user to test it by triggering the skill using one of the
examples from Step 2 in a new Codex session. If Codex does not
auto-detect it → the description is not "pushy" enough → return to Step 6
and revise.

---

## MODE B — Improve Existing Skill

### Step 1 — Read the current skill

```bash
cat skills/skill-name/SKILL.md
# or (user-level)
cat $CODEX_HOME/skills/skill-name/SKILL.md
```

### Step 2 — Diagnose the problem

Ask the user to describe the issue specifically:

- "Codex is not triggering this skill automatically" → description needs
  stronger trigger phrases
- "Codex triggers it at the wrong time" → description is too broad, needs
  negative conditions
- "The output is inconsistent" → steps are ambiguous, need more concrete
  instructions or examples
- "Codex ignores some steps" → steps may be buried or conflicting,
  restructure for clarity
- "The skill is too slow / loads too much" → move large content to
  `references/` and load on demand

### Step 3 — Read learnings.md for related corrections

```bash
cat learnings.md 2>/dev/null | grep -A3 -i "skill\|pattern\|mistake"
```

### Step 4 — Apply targeted improvements

Make surgical edits — do not rewrite the entire skill unless necessary.
After each change, explain what was changed and why.

### Step 5 — Verify improvement

Ask the user to re-test with the same scenario that was failing.
If still not resolved, iterate on Step 4.

---

## .NET-Specific Notes

Apply these whenever the skill being created or improved touches these areas:

**EF Core** → mention AsNoTracking() for read-only queries, always include
CancellationToken in async DB methods, use .Select() projections instead of
loading full entities.

**MediatR** → clarify it is used for in-process messaging, NOT CQRS
read/write separation. Distinguish Command (writes) from Query (reads).

**FluentValidation** → inject DbContext for uniqueness checks, do not perform
async uniqueness validation inside handlers.

**AutoMapper** → chỉ map entity → DTO. KHÔNG BAO GIỜ map request → entity trực tiếp.

**Error handling** → use Result<T> pattern. Do not use exceptions for
business logic flow control.

**Naming** → skill name: kebab-case. .NET classes in examples: PascalCase.
Handlers: [Action][Entity]Handler. Commands: [Action][Entity]Command.
