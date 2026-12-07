---
name: flow-skill-creator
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

Use the template in `skills/flow-skill-creator/skill-template.md` as a starting point.

**Rules for writing the description (most important):**
- Must include explicit trigger phrases
- Write it "pushy" — Codex must know when to use it without the user
  naming the skill explicitly
- Under 100 words, but specific enough to distinguish from other skills
- Viết ngôi thứ ba: "Skill này nên được dùng khi..." thay vì "Hãy dùng skill này khi..."

**Rules for writing the body (Anti-Regression Guardrails):**
- Các bước phải cụ thể và làm được ngay — tránh hướng dẫn chung chung; luôn có ít nhất 1 ví dụ cụ thể (hoặc `Bad vs Good`).
- **Giới hạn `24.000 byte` (Antigravity Preload Limit):** Giữ phần thân `SKILL.md` (không tính frontmatter, tính cả CRLF) **`<= 21.000 byte`** (trần cứng `24.000 byte`). Nếu nội dung dài hơn, tách phần ví dụ dài / mục phụ lục sang `references/appendix.md` kèm con trỏ rõ ở đầu mục trong `SKILL.md` — cấm xóa bớt kiến thức nền tảng.
- **Cấu trúc bắt buộc:** Luôn có `## Done when:` và `## Next step:`; không đánh số heading `## N.` bị trùng hoặc nhảy cóc.
- **Tính di động & không lỗi tham chiếu:**
  - Dùng đúng tên skill đầy đủ prefix (`flow-*`, `ops-*`, `code-*`, `infra-*`); không dùng đường dẫn máy cục bộ, runtime độc quyền (`$CODEX_HOME`-only) hay tên/slug dự án riêng (`docs/PUBLIC_DATA_POLICY.md`).
  - Mọi tool đặc thù (như LSP `mcp__lsp__*`) phải ghi rõ phương án fallback (như `Grep` / `rg`).
  - Mọi đường dẫn trong `references/`, `scripts/`, `docs/` phải trỏ tới file thật hoặc dùng `<placeholder>` rõ ràng.
- Include bash/PowerShell commands where applicable and add .NET-specific notes where relevant (see section below).
- Reference `learnings.md` findings from Step 4

### Step 7 — Create files

For **project-level** skills (AIAgent core), create under `skills/<skill-name>/`:

```bash
mkdir -p skills/<skill-name>
# Write SKILL.md content into skills/<skill-name>/SKILL.md
```

For **user-level** personal skills, create under the host agent's user skills directory (e.g., `~/.codex/skills/<skill-name>/` or `~/.gemini/antigravity/skills/<skill-name>/`).

### Step 7b — Register in skills-routing.md (project-level only)

After creating a project-level skill, append one line to `rules/skills-routing.md`
under the `## Danh Sách Skills` section:

```markdown
- `skills/<skill-name>/SKILL.md` — <one-line description of when to use it>
```

Do this automatically — do not ask the user to do it manually. If this is a new project-level skill in `AIAgent`, also wire it into the workflow graph so it is never an orphan:
- Nối vào `FLOW.md` (nhánh phù hợp hoặc bảng Mục 4) và `WORKFLOW.md` / `agents/*.md` (+ `adapters/claude/agents/*.md`) nếu là skill điều phối/thi công.
- Cập nhật danh mục & tổng số skill trong `README.md`, `docs/QUICKSTART_INTEGRATION.md`, `rules/AGENTS.md`, và `tests/test_plugin_manifest.py` + `tests/test_publication_docs.py`.

### Step 8 — Verify

After creation, confirm the file is correct and passes plugin checks:

```bash
python -m unittest discover -s tests -p "test_*.py"
agy plugin validate .
```

Then ask the user to test it by triggering the skill using one of the
examples from Step 2 in a new session (Codex / Claude Code / Antigravity). If it does not
auto-detect → the description is not "pushy" enough → return to Step 6
and revise.

---

## MODE B — Improve Existing Skill

### Step 1 — Read the current skill

Read `skills/<skill-name>/SKILL.md` (and check `references/` if present).

### Step 2 — Diagnose the problem

Ask the user to describe the issue specifically:

- "Agent is not triggering this skill automatically" → description needs stronger trigger phrases
- "Agent triggers it at the wrong time" → description is too broad, needs negative conditions
- "The output is inconsistent" → steps are ambiguous, need more concrete instructions or examples
- "Agent ignores trailing sections / checklists" → body likely exceeded `24,000 bytes` (Antigravity preload limit); move detailed examples to `references/appendix.md` so the core body stays `<= 21,000 bytes`
- "The skill is too slow / loads too much" → move large reference tables to `references/` and load on demand

### Step 3 — Read learnings.md for related corrections

```bash
cat learnings.md 2>/dev/null | grep -A3 -i "skill\|pattern\|mistake"
```

### Step 4 — Apply targeted improvements

Make surgical edits — do not rewrite the entire skill unless necessary.
After each change, explain what was changed and why.

### Step 5 — Verify improvement

Run the repository suite and plugin validation (`python -m unittest discover -s tests -p "test_*.py"` and `agy plugin validate .`) to confirm zero 24,000-byte warnings, valid graph links, and clean structure; then ask the user to re-test the failing scenario.

---

## MODE C — Eval & Trigger Matrix (Kiểm chứng hiệu quả & chống trùng trigger)

Dùng khi vừa thêm skill mới, sửa `description`, hoặc nghi ngờ 2 skill bị nạp nhầm nhau:

1. **Trigger Matrix & Description Audit**:
   ```bash
   python skills/flow-skill-creator/scripts/eval_triggers.py --skills-dir skills --top 10
   ```
   - Rà các cặp có `Similarity >= 0.15` để làm sắc `description` (thêm điều kiện loại trừ `"Không dùng cho..."`).
   - Sửa mọi warning về thiếu trigger cue (`khi/when/use/trigger`).
2. **Baseline vs Skill Check**: Chạy 2–3 prompt thực tế (1 prompt chuẩn, 1 prompt biên, 1 prompt nhiễu không nên trigger) để kiểm chứng skill tạo ra output tốt hơn model trần và không bị over-trigger.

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

## Done when:
- File `skills/<skill-name>/SKILL.md` đạt chuẩn cấu trúc (< 24.000 byte body), đã đăng ký trong `rules/skills-routing.md`, cập nhật bảng tra cứu/test (nếu là project skill) và pass `unittest` + `agy plugin validate .`.

## Next step:
- Thử kích hoạt skill mới trong phiên làm việc mới để kiểm chứng auto-discovery và tinh chỉnh description nếu cần.
