"""Regression checks for build-time sources in the repository auditor."""
import importlib.util
from pathlib import Path
import unittest
import tempfile
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("repo_audit", Path(__file__).with_name("repo_audit.py"))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)

class BuildSourceTests(unittest.TestCase):
    def test_cfd_placeholder_checks_the_expanded_javascript(self):
        code = "const embedded=/*__CFD_FIELDS__*/;"
        reads = {"research/ssw/02-separation-model/model/fields.json": '{"cases":[]}'}
        checked = audit.javascript_source("research/ssw/02-separation-model/model/cfd.js", code, reads.__getitem__)
        self.assertEqual(checked, 'const embedded={"cases":[]};')
        self.assertEqual(audit.check_js(checked, True), "")

    def test_broken_template_data_is_not_hidden(self):
        with self.assertRaises(ValueError):
            audit.javascript_source("research/ssw/02-separation-model/model/cfd.js",
                                    "const a=/*__CFD_FIELDS__*/;", lambda p: "{bad")

    def test_unknown_source_is_not_silently_treated_as_template(self):
        code = "const a=/*__CFD_FIELDS__*/;"
        self.assertEqual(audit.javascript_source("other.js", code, lambda p: "{}"), code)
        self.assertTrue(audit.check_js(code, True))

    def test_build_import_requires_the_builder_and_target(self):
        self.assertEqual(audit.generated_import("game/v08/base/human.js", "./asset.js"),
                         ("game/v08/base/build.py", "game/v0731/mpfb-player.json"))
        self.assertIsNone(audit.generated_import("unrelated.js", "./asset.js"))

    def test_missing_generated_target_remains_a_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "game/v08/base/human.js"
            builder = root / "game/v08/base/build.py"
            source.parent.mkdir(parents=True)
            source.write_text("import {asset} from './asset.js';", encoding="utf-8")
            builder.write_text("# build fixture", encoding="utf-8")
            with patch.object(audit, "ROOT", root), patch.object(audit, "files", return_value=iter([source, builder])):
                result = audit.scan()
            self.assertEqual(result["issues"], [["game/v08/base/human.js", 1, "local link", "./asset.js"]])

    def test_parser_cache_preserves_an_error(self):
        audit.JS_CACHE.clear()
        with patch.object(audit.subprocess, "run") as run:
            run.return_value.stderr = "SyntaxError: test fixture"
            self.assertEqual(audit.check_js("const =;", True), "SyntaxError: test fixture")
            self.assertEqual(audit.check_js("const =;", True), "SyntaxError: test fixture")
            self.assertEqual(run.call_count, 1)
            audit.check_js("const =;", False)
            self.assertEqual(run.call_count, 2)
        audit.JS_CACHE.clear()

if __name__ == "__main__":
    unittest.main()
