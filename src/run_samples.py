"""Run the sample requests and save outputs and execution logs."""
import json
from datetime import datetime, timezone
from pathlib import Path

from src.agent_workflow import process_request

ROOT = Path(__file__).resolve().parents[1]
CASES_FILE = ROOT / "tests" / "sample_requests.json"
LOG_DIR = ROOT / "logs"


def main():
    cases = json.loads(CASES_FILE.read_text(encoding="utf-8"))
    results = []
    lines = [f"Run at {datetime.now(timezone.utc).isoformat()}"]

    for case in cases:
        output = process_request(case["request"])
        passed = output["decision"] == case["expected"]
        results.append({**case, "output": output, "passed": passed})

        lines.append(f"\n[{'PASS' if passed else 'FAIL'}] {case['name']}")
        lines.append(f"  input: {json.dumps(case['request'])}")
        for step in output["trace"]:
            result = step.get("output", step.get("error"))
            lines.append(
                f"  tool: {step['tool']} ({step['latency_ms']} ms) -> {result}"
            )
        lines.append(f"  decision: {output['decision']}")
        lines.append(f"  reason: {output['reason']}")
        lines.append(f"  total latency: {output['latency_ms']} ms")

    passed_count = sum(result["passed"] for result in results)
    lines.append(f"\n{passed_count}/{len(results)} cases passed")

    LOG_DIR.mkdir(exist_ok=True)
    (LOG_DIR / "execution.log").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (LOG_DIR / "sample_outputs.json").write_text(
        json.dumps(results, indent=2), encoding="utf-8"
    )
    print("\n".join(lines))


if __name__ == "__main__":
    main()
