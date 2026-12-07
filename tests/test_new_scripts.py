import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, path: Path):
    prev_dont_write = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        sys.modules[name] = module
        spec.loader.exec_module(module)
        return module
    finally:
        sys.dont_write_bytecode = prev_dont_write


SHARD_MOD = load_module("shard_doc", ROOT / "skills/flow-requirements-elicitation/scripts/shard_doc.py")
EVAL_MOD = load_module("eval_triggers", ROOT / "skills/flow-skill-creator/scripts/eval_triggers.py")


class ShardAndEvalTests(unittest.TestCase):
    def test_shard_doc_is_lossless_and_creates_compact_index(self) -> None:
        sample = (
            "# Intro\n"
            + ("Line of intro context.\n" * 40)
            + "## Business Rules\n"
            + "```python\n# not a heading\ndef f():\n    pass\n```\n"
            + ("Rule detail line.\n" * 80)
            + "## Edge Cases\n"
            + ("Edge case detail line.\n" * 80)
        )
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "ba-spec.md"
            src.write_text(sample, encoding="utf-8")

            result = SHARD_MOD.shard_document(src, max_lines=60, max_bytes=3000)
            self.assertTrue(result["sharded"])
            self.assertGreaterEqual(result["shard_count"], 3)

            index_path = Path(result["index_path"])
            self.assertTrue(index_path.is_file())
            self.assertLessEqual(len(index_path.read_text(encoding="utf-8").splitlines()), 180)

            rebuilt = "".join(
                Path(item["path"]).read_text(encoding="utf-8") for item in result["shards"]
            )
            self.assertEqual(rebuilt, sample)

    def test_shard_doc_rejects_binary_file_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "spec.docx"
            bad.write_bytes(b"\x50\x4b\x03\x04\xff\xfe\x00")
            with self.assertRaises(ValueError):
                SHARD_MOD.shard_document(bad)

    def test_eval_triggers_scans_all_skills(self) -> None:
        report = EVAL_MOD.analyze_skills(ROOT / "skills", top_n=5)
        skill_count = len(list((ROOT / "skills").glob("*/SKILL.md")))
        self.assertEqual(report["count"], skill_count)


if __name__ == "__main__":
    unittest.main()
