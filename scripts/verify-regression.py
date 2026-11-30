#!/usr/bin/env python3
"""Reject failed, incomplete or unexpectedly skipped full regression runs."""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_SKIPS = {
    ("com.example.coalawebbackend.education.EducationIntegrationTest."
     "gradesEveryNewStaticProblemFromTheEncryptedRelease()"),
    ("com.example.coalawebbackend.education.EducationIntegrationTest."
     "installsTheEncryptedReleaseAndPreservesExistingChanges()"),
    ("com.example.coalawebbackend.education.EducationIntegrationTest."
     "importsTheSuppliedLatest120ProblemsSixTracksAndFourDocumentsIntoTheDatabase()"),
}
REQUIRED = {
    "PostgresUpgradeRegressionTest", "ChatRedisTransportTest", "TokenStoreCompatibilityTest",
    "PostListQueryTest", "EducationIntegrationTest", "JudgeIntegrationTest",
    "NotificationRedisTransportTest", "FeedbackIntegrationTest", "JudgeProgressRuntimeTest",
}


def main():
    cases = []
    for path in sorted((ROOT / "build/test-results/test").glob("TEST-*.xml")):
        cases.extend(ET.parse(path).getroot().iter("testcase"))
    failures = [f'{case.get("classname")}.{case.get("name")}' for case in cases
                if case.find("failure") is not None or case.find("error") is not None]
    skipped = [f'{case.get("classname")}.{case.get("name")}' for case in cases
               if case.find("skipped") is not None]
    present = {case.get("classname", "").split(".")[-1] for case in cases
               if case.find("skipped") is None}
    expected = set(REQUIRED)
    for source in (ROOT / "src/test/java").rglob("*.java"):
        if re.search(r"@(Test|ParameterizedTest|RepeatedTest|TestFactory)\b", source.read_text(encoding="utf-8")):
            expected.add(source.stem)
    present.update(name.split("$")[0] for name in list(present))
    missing = sorted(expected - present)
    allowed = set() if os.environ.get("COALA_REQUIRE_PRIVATE_FIXTURES") == "1" else ALLOWED_SKIPS
    unexpected = sorted(set(skipped) - allowed)
    summary = {"total": len(cases), "passed": len(cases) - len(failures) - len(skipped),
               "failures": failures, "skipped": skipped, "unexpected_skips": unexpected,
               "missing_required_suites": missing,
               "expected_suites": len(expected),
               "private_fixture_coverage_complete": not skipped,
               "gate_passed": bool(cases) and not (failures or unexpected or missing)}
    output = ROOT / "build/regression-summary.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=True, indent=2))
    return 0 if summary["gate_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
