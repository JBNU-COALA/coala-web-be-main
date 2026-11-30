import contextlib
import importlib.util
import io
import json
import os
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("regression_gate", Path(__file__).with_name("verify-regression.py"))
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class RegressionGateTests(unittest.TestCase):
    def evaluate(self, *, omit=None, skip=None, strict=False, extra_source=False):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            results = root / "build/test-results/test"
            results.mkdir(parents=True)
            suite = ET.Element("testsuite")
            for name in gate.REQUIRED - {omit}:
                ET.SubElement(suite, "testcase", classname="example." + name, name="passes()")
            if skip:
                classname, name = skip.rsplit(".", 1)
                ET.SubElement(ET.SubElement(suite, "testcase", classname=classname, name=name), "skipped")
            if extra_source:
                source = root / "src/test/java/NewFeatureTest.java"
                source.parent.mkdir(parents=True)
                source.write_text("class NewFeatureTest { @Test void runs() {} }", encoding="utf-8")
            ET.ElementTree(suite).write(results / "TEST-fixture.xml")
            with patch.object(gate, "ROOT", root), patch.dict(os.environ, {"COALA_REQUIRE_PRIVATE_FIXTURES": "1" if strict else "0"}), contextlib.redirect_stdout(io.StringIO()):
                status = gate.main()
            return status, json.loads((root / "build/regression-summary.json").read_text(encoding="utf-8"))

    def test_missing_database_suite_and_new_unexecuted_suite_fail(self):
        self.assertEqual(1, self.evaluate(omit="PostgresUpgradeRegressionTest")[0])
        status, report = self.evaluate(extra_source=True)
        self.assertEqual(1, status)
        self.assertIn("NewFeatureTest", report["missing_required_suites"])

    def test_unexpected_skip_fails_even_if_other_cases_pass(self):
        self.assertEqual(1, self.evaluate(skip="example.FeatureTest.unexpected()")[0])

    def test_private_fixture_exception_is_visible_and_strict_mode_rejects_it(self):
        private = min(gate.ALLOWED_SKIPS)
        status, report = self.evaluate(skip=private)
        self.assertEqual(0, status)
        self.assertFalse(report["private_fixture_coverage_complete"])
        self.assertEqual(1, self.evaluate(skip=private, strict=True)[0])
