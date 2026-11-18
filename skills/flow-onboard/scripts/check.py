#!/usr/bin/env python3
"""
check.py - kiểm tra story.json trước khi giao.

Usage:
  python check.py story.json                 # kiểm tra tĩnh
  python check.py story.json --render OUTDIR # kiểm tra tĩnh + build + chụp từng bước mọi ngôn ngữ

Exit code 0 = không có lỗi (có thể còn cảnh báo), 1 = có lỗi.
"""
import json
import re
import sys
import argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent

LEVELS = {"low", "medium", "high", "ultra"}
SKELETONS = {"su-viec", "giai-thich", "thay-doi", "quyet-dinh", "trang-thai", "huong-dan", "custom"}
NOTE_TYPES = {"illustration", "assumption", "proposal", "unconfirmed", "target", "source"}
LABELLED_BASIS = {"illustration", "assumption", "proposal", "unconfirmed", "target"}
PATTERNS = {"grid", "timeline", "bars", "flow", "compare", "stats", "list", "checks", "custom",
            "sequence", "states", "heatmap", "slider", "calc", "quiz"}
FORMATS = {"stepper", "scroll", "onepage"}
STYLES = {"clean", "dark", "sketch", "editorial"}
LAYOUTS = {"split", "hero", "center"}

# Cụm từ "rò rỉ yêu cầu": chỉ dẫn cho người viết lọt vào nội dung cho người đọc.
LEAK = {
    "vi": ["đọc nhanh", "đọc trong 1 phút", "đọc trong một phút", "hiểu trong 1 phút", "hiểu trong một phút", "tóm tắt trong 1 phút", "1 phút là hiểu", "dễ hiểu", "dành cho người mới",
           "giải thích đơn giản", "theo yêu cầu", "như đã yêu cầu", "đọc phần", "các phần sau", "phần dưới đây",
           "hình dưới đây", "sơ đồ dưới đây", "tài liệu này", "ngắn gọn", "siêu dễ", "cực kỳ dễ"],
    "en": ["read in 1 minute", "read in one minute", "1-minute read", "understand in 1 minute", "quick read", "easy to understand", "for beginners", "for newcomers",
           "simple explanation", "as requested", "per your request", "read this section", "the following sections",
           "the diagram below", "the image below", "this document", "super easy", "in short"],
    "ja": ["1分でわかる", "1分で読める", "一分でわかる", "わかりやすく", "分かりやすく", "初心者向け", "簡単に説明", "ご依頼", "ご要望により",
           "以下の図", "本資料では"],
}
GENERIC_TITLES = {
    "vi": {"tóm tắt", "tóm lại", "giới thiệu", "tổng quan", "kết luận", "nội dung chính", "mở đầu"},
    "en": {"summary", "overview", "introduction", "conclusion", "recap", "intro"},
    "ja": {"まとめ", "概要", "はじめに", "結論"},
}
SENSITIVE = [
    ("email", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("ip", re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b")),
    ("jwt", re.compile(r"eyJ[\w-]{10,}\.[\w-]{10,}\.[\w-]{5,}")),
    ("secret", re.compile(r"(?i)\b(bearer|api[_-]?key|token|secret|password|passwd)\b\s*[:=]\s*\S+")),
    ("hex-token", re.compile(r"\b[0-9a-fA-F]{32,}\b")),
    ("path", re.compile(r"(?:[A-Za-z]:\\[^\s]+)|(?:/(?:home|Users|var|etc|opt|srv)/[^\s]+)")),
    ("internal-host", re.compile(r"\b(?:localhost|[\w-]+\.(?:local|internal|lan|corp))\b")),
]
# Khóa không chứa chữ hiển thị (cấu trúc, trạng thái, số).
STRUCT_KEYS = {"pattern", "anim", "status", "from", "to", "col", "lane", "id", "max", "blocks", "together",
               "reveal", "showMiss", "headSpan", "rowCount", "colCount", "cells", "order", "highlight", "kind",
               "type", "at", "dim", "decimals", "html", "links", "focus", "state", "shape", "value", "basis",
               "sources", "during", "_uid", "expr", "valueExpr", "maxExpr", "if", "min", "step",
               "answer", "values", "scale", "path", "current", "start", "row", "decimals", "format", "unit_", "layout"}
LIMITS = {"title": {"default": 70, "ja": 36}, "body": {"default": 260, "ja": 130}, "chip": {"default": 120, "ja": 60}}


EXPR_FUNCS = {"min", "max", "round", "floor", "ceil", "abs"}
EXPR_TOKEN = re.compile(r"\s*(?:(\d*\.?\d+)|([A-Za-z_][A-Za-z0-9_]*)|(<=|>=|==|!=|&&|\|\||[-+*/%()<>!,]))")


def expr_problems(src, names):
    """Kiểm tra biểu thức calc: chỉ số, tên input, + - * / %, so sánh, && ||, min max round floor ceil abs."""
    s, pos, toks = str(src), 0, []
    while pos < len(s):
        m = EXPR_TOKEN.match(s, pos)
        if not m or m.end() == pos:
            if s[pos:].strip() == "":
                break
            return f"ký tự không hợp lệ ở vị trí {pos}: '{s[pos:pos + 8]}'"
        toks.append(m.group(0).strip())
        if m.group(2) and m.group(2) not in names and m.group(2) not in EXPR_FUNCS:
            return f"tên '{m.group(2)}' không phải input hoặc hàm cho phép"
        pos = m.end()
    if toks.count("(") != toks.count(")"):
        return "ngoặc không cân"
    return None


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s)


def sentences(s, lang):
    s = strip_tags(s).strip()
    if not s:
        return 0
    if lang == "ja":
        parts = [p for p in re.split(r"(?<=[。！？])", s) if p.strip()]
    else:
        parts = [p for p in re.split(r"(?<=[.!?])\s+", s) if p.strip()]
    return len(parts)


def localized_values(v, langs):
    if isinstance(v, dict):
        return {k: str(v.get(k, "")) for k in langs if k in v}
    if isinstance(v, (str, int, float)):
        return {lang: str(v) for lang in langs}
    return {}


class Report:
    def __init__(self):
        self.errors, self.warnings, self.infos = [], [], []

    def err(self, where, msg):
        self.errors.append(f"[LỖI] {where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"[CẢNH BÁO] {where}: {msg}")

    def info(self, where, msg):
        self.infos.append(f"[GHI CHÚ] {where}: {msg}")

    def ok(self):
        return not self.errors


def walk_strings(node, path, out):
    """Collect (path, value) for every renderable text field inside a visual spec."""
    if isinstance(node, dict):
        if node and all(isinstance(k, str) and len(k) <= 3 and k.isalpha() and k.islower() for k in node.keys()) \
                and all(isinstance(x, str) for x in node.values()):
            out.append((path, node))
            return
        for k, v in node.items():
            if k in STRUCT_KEYS:
                continue
            walk_strings(v, f"{path}.{k}", out)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk_strings(v, f"{path}[{i}]", out)
    elif isinstance(node, str):
        out.append((path, node))


def static_check(story):
    r = Report()
    langs = story.get("langs") or ["vi"]
    allow = [a.lower() for a in (story.get("lint", {}) or {}).get("allow", [])]
    multi = len(langs) > 1

    brief = story.get("brief")
    if not isinstance(brief, dict):
        r.err("brief", "thiếu brief (người nhận, phạm vi chia sẻ, mức, khung xương). Brief không bao giờ hiển thị nhưng bắt buộc có.")
        brief = {}
    level = brief.get("level", "medium")
    sharing = brief.get("sharing")
    if level not in LEVELS:
        r.err("brief.level", f"'{level}' không hợp lệ ({', '.join(sorted(LEVELS))})")
    if sharing not in ("internal", "external"):
        r.err("brief.sharing", "phải là 'internal' hoặc 'external' (quyết định cái gì được hiện)")
    for k in ("recipient", "purpose", "skeleton"):
        if not brief.get(k):
            r.err(f"brief.{k}", "bắt buộc")
    if brief.get("skeleton") and brief["skeleton"] not in SKELETONS:
        r.warn("brief.skeleton", f"'{brief['skeleton']}' không nằm trong danh sách khung xương đã biết")

    if story.get("format", "stepper") not in FORMATS:
        r.err("format", f"phải là một trong {sorted(FORMATS)}")
    if story.get("style", "clean") not in STYLES:
        r.err("style", f"phải là một trong {sorted(STYLES)}")
    meta = story.get("meta") or {}
    if not meta.get("title"):
        r.err("meta.title", "bắt buộc")

    steps = story.get("steps") or []
    if len(steps) < 2:
        r.err("steps", "cần ít nhất 2 bước")
    if len(steps) > 12:
        r.warn("steps", f"{len(steps)} bước, quá dài; cân nhắc gộp hoặc tách thành 2 trang")

    texts = []  # (where, kind, value)
    for f in ("title", "subtitle", "footer"):
        if meta.get(f):
            texts.append((f"meta.{f}", "meta", meta[f]))

    for i, s in enumerate(steps):
        w = f"bước {i + 1}"
        if not s.get("title"):
            r.err(w, "thiếu tiêu đề")
        texts.append((f"{w}.title", "title", s.get("title", "")))
        if s.get("body"):
            texts.append((f"{w}.body", "body", s["body"]))
        chips = s.get("chips") or []
        if len(chips) > 2:
            r.warn(w, f"{len(chips)} chip; tối đa nên là 2")
        for j, c in enumerate(chips):
            texts.append((f"{w}.chips[{j}]", "chip", c.get("text", "")))
        for j, c in enumerate(s.get("checks") or []):
            texts.append((f"{w}.checks[{j}]", "chip", c.get("text", "")))
            texts.append((f"{w}.checks[{j}].verdict", "chip", c.get("verdict", "")))
        notes = s.get("notes") or ([s["note"]] if s.get("note") else [])
        for j, n in enumerate(notes):
            if n.get("type") not in NOTE_TYPES:
                r.err(f"{w}.note", f"type phải là một trong {sorted(NOTE_TYPES)}")
            texts.append((f"{w}.note", "chip", n.get("text", "")))
        if s.get("alt"):
            texts.append((f"{w}.alt", "alt", s["alt"]))
        elif s.get("visual"):
            r.warn(w, "thiếu alt (mô tả hình cho trình đọc màn hình)")

        basis = s.get("basis", "fact")
        if basis in LABELLED_BASIS and not any(n.get("type") == basis for n in notes):
            r.err(w, f"basis='{basis}' nhưng không có note type '{basis}' hiển thị trên trang")
        if basis == "fact":
            has_num = bool(re.search(r"\d", json.dumps(s.get("body", ""), ensure_ascii=False) + json.dumps(s.get("title", ""), ensure_ascii=False)))
            if level in ("high", "ultra") and not s.get("sources"):
                r.err(w, f"mức {level}: bước dựa trên sự thật phải có 'sources'")
            elif level == "medium" and has_num and not s.get("sources"):
                r.warn(w, "có số liệu nhưng không ghi 'sources'")

        if s.get("layout", "split") not in LAYOUTS:
            r.err(w, f"layout phải là một trong {sorted(LAYOUTS)}")
        vis = s.get("visual")
        vlist = vis if isinstance(vis, list) else ([vis] if vis else [])
        for v in list(vlist):
            if isinstance(v, dict) and v.get("pattern") == "slider":
                vlist = vlist + [x for x in (v.get("before"), v.get("after")) if isinstance(x, dict)]
        for k, v in enumerate(vlist):
            pat = v.get("pattern")
            if pat not in PATTERNS:
                r.err(f"{w}.visual[{k}]", f"pattern '{pat}' không tồn tại ({', '.join(sorted(PATTERNS))})")
            if pat == "custom":
                h = v.get("html", "")
                if re.search(r"<script|\son\w+\s*=|javascript:", h, re.I):
                    r.err(f"{w}.visual[{k}]", "custom html không được chứa script hoặc thuộc tính on*")
            if pat == "timeline" and len(v.get("points") or []) > 7:
                r.warn(f"{w}.visual[{k}]", "timeline quá 7 điểm sẽ chật")
            if pat == "calc":
                names = {i.get("id") for i in v.get("inputs", []) if i.get("id")}
                exprs = [o.get("expr") for o in v.get("outputs", [])]
                exprs += [rule.get("if") for o in v.get("outputs", []) for rule in o.get("status", [])]
                b = v.get("bars") or {}
                exprs += [row.get("valueExpr") for row in b.get("rows", [])] + [b.get("maxExpr"), (b.get("limit") or {}).get("valueExpr")]
                for e in exprs:
                    if e is None:
                        continue
                    pr = expr_problems(e, names)
                    if pr:
                        r.err(f"{w}.visual[{k}]", f"biểu thức \"{e}\": {pr}")
            if pat == "quiz":
                for qi, q in enumerate(v.get("questions", [])):
                    if not isinstance(q.get("answer"), int) or not (0 <= q["answer"] < len(q.get("options", []))):
                        r.err(f"{w}.visual[{k}].questions[{qi}]", "answer phải là chỉ số của một option")
            if pat == "sequence":
                ids = {p_.get("id") for p_ in v.get("participants", [])}
                for mi, m_ in enumerate(v.get("messages", [])):
                    if m_.get("from") not in ids or m_.get("to") not in ids:
                        r.err(f"{w}.visual[{k}].messages[{mi}]", "from/to phải là id của participants")
                if len(ids) > 5:
                    r.warn(f"{w}.visual[{k}]", "sơ đồ trình tự quá 5 bên sẽ chật trên điện thoại")
            if pat == "flow":
                ncol = max([n.get("col", 0) for n in v.get("nodes", [])] + [0]) + 1
                if v.get("lanes") and ncol >= 4:
                    r.warn(f"{w}.visual[{k}]", f"luồng có làn với {ncol} cột sẽ phải cuộn ngang trên điện thoại; cân nhắc ≤ 3 cột hoặc dùng checks")
            if pat == "grid" and ((v.get("cols") and len(v["cols"]) > 24) or (v.get("colCount", 0) > 24)):
                r.warn(f"{w}.visual[{k}]", "lưới quá 24 cột sẽ khó đọc trên điện thoại")
            out = []
            walk_strings(v, f"{w}.visual[{k}]", out)
            for p, val in out:
                texts.append((p, "visual", val))

    for where, kind, val in texts:
        vals = localized_values(val, langs)
        if isinstance(val, dict):
            missing = [l for l in langs if not str(val.get(l, "")).strip()]
            if missing:
                r.err(where, f"thiếu bản dịch: {', '.join(missing)}")
        elif multi and isinstance(val, str) and re.search(r"[^\W\d_]", val) and re.search(r"\s", val.strip()):
            r.warn(where, f"chuỗi chưa dịch: \"{val[:40]}\" (bỏ qua nếu là tên riêng/mã)")
        for lang, text in vals.items():
            plain = strip_tags(text)
            low = plain.lower()
            for phrase in LEAK.get(lang, []) + (LEAK["en"] if lang not in LEAK else []):
                if phrase.lower() in low and phrase.lower() not in allow:
                    r.err(f"{where} [{lang}]", f"rò rỉ yêu cầu: \"{phrase}\" (nói về tài liệu/người viết, không nói về sự việc)")
            if kind in LIMITS:
                lim = LIMITS[kind].get(lang, LIMITS[kind]["default"])
                if len(plain) > lim:
                    r.warn(f"{where} [{lang}]", f"{len(plain)} ký tự, nên ≤ {lim}")
            if kind == "body" and sentences(text, lang) > 2:
                r.warn(f"{where} [{lang}]", f"{sentences(text, lang)} câu, tối đa nên là 2")
            if kind == "title" and plain.strip().lower().rstrip(".:") in GENERIC_TITLES.get(lang, set()):
                r.err(f"{where} [{lang}]", f"tiêu đề là nhãn chung \"{plain}\"; tiêu đề phải là kết luận của bước")
            if sharing == "external":
                for name, rx in SENSITIVE:
                    if rx.search(plain):
                        r.err(f"{where} [{lang}]", f"dữ liệu nhạy cảm ({name}) trong tài liệu gửi ra ngoài; chạy redact.py hoặc bỏ")
    if not r.errors:
        r.info("story", f"{len(steps)} bước · {len(langs)} ngôn ngữ · mức {level} · {sharing}")
    return r


def render_check(story_path, outdir, report):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        report.warn("render", "không có playwright; bỏ qua kiểm tra hiển thị")
        return
    sys.path.insert(0, str(HERE))
    from build import build_html
    outdir = Path(outdir).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    html_path = outdir / "preview.html"
    html_path.write_text(build_html(json.loads(Path(story_path).read_text(encoding="utf-8"))), encoding="utf-8")
    shots = {}
    clip_sel = [".text h2", ".chip", ".check", ".fl-node", ".b-name", ".stat .v", ".cmp-it", ".lst li", ".legend span", ".g-head div"]
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for (w, h, tag) in [(1200, 820, "desktop"), (390, 844, "mobile")]:
            page = browser.new_page(viewport={"width": w, "height": h}, reduced_motion="reduce")
            errs = []
            page.on("pageerror", lambda e: errs.append(str(e)))
            page.on("console", lambda m: errs.append(m.text) if m.type == "error" and "Failed to load resource" not in m.text else None)
            page.goto(html_path.as_uri())
            page.wait_for_timeout(300)
            info = page.evaluate("window.__onboard ? {count: window.__onboard.count, langs: window.__onboard.langs, format: window.__onboard.format} : null")
            if not info:
                report.err(f"render/{tag}", "trang không khởi tạo được (window.__onboard không tồn tại)")
                continue
            for lang in info["langs"]:
                page.evaluate(f"window.__onboard.setLang({json.dumps(lang)})")
                for i in range(info["count"]):
                    where = f"render/{tag}/{lang}/bước {i + 1}"
                    try:
                        page.evaluate(f"window.__onboard.go({i})")
                    except Exception as e:  # lỗi dựng hình của bước này
                        report.err(where, f"lỗi khi dựng bước: {str(e).splitlines()[0][:160]}")
                        continue
                    page.wait_for_timeout(120)
                    res = page.evaluate("""([sels, i]) => {
                      const d = document.documentElement, v = window.__onboard.visual(i);
                      const clipped = [], overlaps = [];
                      sels.forEach(s => document.querySelectorAll(s).forEach(e => {
                        if (e.scrollWidth > e.clientWidth + 1 && (s === '.fl-node' || getComputedStyle(e).overflow !== 'visible')) clipped.push(s + ': ' + (e.textContent || '').trim().slice(0, 30));
                      }));
                      const hit = (a, b, pad) => !(a.right <= b.left + pad || b.right <= a.left + pad || a.bottom <= b.top + pad || b.bottom <= a.top + pad);
                      const els = Array.from(v.querySelectorAll('.fl-el')).map(e => ({ e, r: e.getBoundingClientRect() }));
                      const nodes = Array.from(v.querySelectorAll('.fl-node')).map(e => ({ e, r: e.getBoundingClientRect() }));
                      els.forEach((a, idx) => {
                        nodes.forEach(n => { if (hit(a.r, n.r, 1)) overlaps.push((a.e.textContent || '').trim().slice(0, 24) + ' <-> node'); });
                        for (let j = idx + 1; j < els.length; j++) if (hit(a.r, els[j].r, 1)) overlaps.push((a.e.textContent || '').trim().slice(0, 20) + ' <-> ' + (els[j].e.textContent || '').trim().slice(0, 20));
                      });
                      return { pageOverflow: d.scrollWidth > window.innerWidth + 1, visOverflow: v.scrollWidth > v.clientWidth + 2,
                               visEmpty: v.children.length === 0, clipped: clipped, overlaps: overlaps };
                    }""", [clip_sel, i])
                    if res["pageOverflow"]:
                        report.err(where, "trang tràn ngang")
                    if res["visOverflow"]:
                        report.err(where, "hình tràn khỏi khung")
                    for ov in res.get("overlaps", [])[:4]:
                        report.warn(where, f"nhãn sơ đồ đè lên phần tử khác: {ov}")
                    if res["visEmpty"] and story_has_visual(story_path, i):
                        report.err(where, "hình không hiển thị")
                    for c in res["clipped"][:4]:
                        report.warn(where, f"chữ bị cắt: {c}")
                    if info.get("format") == "onepage" and i > 0:
                        continue
                    shot = outdir / f"{tag}-{lang}-{i + 1:02d}.png"
                    page.screenshot(path=str(shot), full_page=(tag == "mobile" or info.get("format") == "onepage"))
                    shots.setdefault((tag, lang), []).append(shot)
            for e in errs:
                report.err(f"render/{tag}", f"lỗi JavaScript: {e}")
            page.close()
        browser.close()
    try:
        from PIL import Image
        for (tag, lang), files in shots.items():
            ims = [Image.open(f) for f in files]
            tw = 600 if tag == "desktop" else 300
            th = int(ims[0].height * tw / ims[0].width) if tag == "desktop" else 640
            cols = 2 if tag == "desktop" else 4
            rows = (len(ims) + cols - 1) // cols
            sheet = Image.new("RGB", (tw * cols, th * rows), "white")
            for k, im in enumerate(ims):
                im2 = im.copy()
                im2.thumbnail((tw, th) if tag == "desktop" else (tw, 10000))
                sheet.paste(im2.crop((0, 0, min(tw, im2.width), min(th, im2.height))), ((k % cols) * tw, (k // cols) * th))
            sheet.save(outdir / f"sheet-{tag}-{lang}.png")
        report.info("render", f"ảnh chụp và sheet-*.png nằm trong {outdir}")
    except Exception as e:  # pillow optional
        report.info("render", f"không tạo được contact sheet ({e})")


def story_has_visual(story_path, i):
    s = json.loads(Path(story_path).read_text(encoding="utf-8"))
    return bool((s.get("steps") or [])[i].get("visual"))


def main():
    ap = argparse.ArgumentParser(description="Kiểm tra story.json của skill onboard")
    ap.add_argument("story")
    ap.add_argument("--render", metavar="OUTDIR", help="build và chụp từng bước mọi ngôn ngữ vào OUTDIR")
    ap.add_argument("--json", action="store_true", help="in kết quả dạng JSON")
    a = ap.parse_args()
    story = json.loads(Path(a.story).read_text(encoding="utf-8"))
    rep = static_check(story)
    if a.render:
        render_check(a.story, a.render, rep)
    if a.json:
        print(json.dumps({"errors": rep.errors, "warnings": rep.warnings, "infos": rep.infos}, ensure_ascii=False, indent=2))
    else:
        for line in rep.errors + rep.warnings + rep.infos:
            print(line)
        print(f"\n=> {len(rep.errors)} lỗi, {len(rep.warnings)} cảnh báo")
    sys.exit(0 if rep.ok() else 1)


if __name__ == "__main__":
    main()
