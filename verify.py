#!/usr/bin/env python3
"""Verify that observability is configured and the term_verifier subagent exists."""

import sys
from pathlib import Path

ROOT = Path(__file__).parent

PASS = "\033[32m✓ PASS\033[0m"
FAIL = "\033[31m✗ FAIL\033[0m"


def check(label: str, ok: bool, detail: str = "") -> bool:
    status = PASS if ok else FAIL
    line = f"  {status}  {label}"
    if detail:
        line += f"\n         {detail}"
    print(line)
    return ok


def section(title: str) -> None:
    print(f"\n{title}")
    print("-" * len(title))


def verify_observability() -> bool:
    section("Observability configuration")
    results = []

    example = ROOT / "observability" / "otel.env.local"
    exists = example.is_file()
    results.append(check("observability/otel.env.local exists", exists))
    if not exists:
        for var in [
            "CLAUDE_CODE_ENABLE_TELEMETRY",
            "OTEL_METRICS_EXPORTER",
            "OTEL_LOGS_EXPORTER",
            "OTEL_EXPORTER_OTLP_PROTOCOL",
            "OTEL_EXPORTER_OTLP_ENDPOINT",
            "OTEL_EXPORTER_OTLP_HEADERS",
        ]:
            results.append(check(f"{var} present", False, "file missing"))
        return False

    content = example.read_text()

    required_vars = {
        "CLAUDE_CODE_ENABLE_TELEMETRY": "CLAUDE_CODE_ENABLE_TELEMETRY=1",
        "OTEL_METRICS_EXPORTER":        "OTEL_METRICS_EXPORTER=otlp",
        "OTEL_LOGS_EXPORTER":           "OTEL_LOGS_EXPORTER=otlp",
        "OTEL_EXPORTER_OTLP_PROTOCOL":  "OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf",
        "OTEL_EXPORTER_OTLP_ENDPOINT":  "OTEL_EXPORTER_OTLP_ENDPOINT",
        "OTEL_EXPORTER_OTLP_HEADERS":   "OTEL_EXPORTER_OTLP_HEADERS",
    }
    for label, needle in required_vars.items():
        results.append(check(f"{label} present", needle in content))

    return all(results)


def verify_term_verifier() -> bool:
    section("term_verifier subagent")
    results = []

    agent_file = ROOT / ".claude" / "agents" / "term_verifier.md"
    exists = agent_file.is_file()
    results.append(check(".claude/agents/term_verifier.md exists", exists))
    if not exists:
        return False

    content = agent_file.read_text()

    checks = [
        ("name: term_verifier in frontmatter",     "name: term_verifier"),
        ("describes extracting key terms",          "key term"),
        ("requires at least 5 terms",               "5"),
        ("specifies case-insensitive search",       "case-insensitive"),
        ("specifies use of Read tool",              "Read tool"),
        ("defines coverage report output format",   "Term Coverage Report"),
        ("lists present/missing term classification","missing"),
        ("describes guardrails section",            "Guardrails"),
    ]
    for label, needle in checks:
        results.append(check(label, needle.lower() in content.lower()))

    return all(results)


def main() -> int:
    print("=== Solution verification ===")
    obs_ok = verify_observability()
    tv_ok = verify_term_verifier()

    section("Summary")
    check("Observability configured", obs_ok)
    check("term_verifier subagent configured", tv_ok)

    all_ok = obs_ok and tv_ok
    print()
    if all_ok:
        print("\033[32mAll checks passed.\033[0m")
    else:
        print("\033[31mSome checks failed — see details above.\033[0m")

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
