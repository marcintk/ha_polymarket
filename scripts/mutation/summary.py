import re
import subprocess
import sys
from collections import Counter

LINE = re.compile(r"^\s*(\S+)__mutmut_\d+: (.+?)\s*$")
DETECTED = ("killed", "timeout")
VALID = ("killed", "timeout", "survived", "suspicious", "no tests")


def parse_results(text):
    counts = Counter()
    for line in text.splitlines():
        match = LINE.match(line)
        if match:
            counts[match.group(2)] += 1
    return counts


def score(counts):
    valid = sum(counts.get(status, 0) for status in VALID)
    if valid == 0:
        return None
    return sum(counts.get(status, 0) for status in DETECTED) / valid * 100


def row(name, counts):
    value = score(counts)
    shown = "n/a" if value is None else f"{value:.2f}"
    cells = [counts.get(key, 0) for key in ("killed", "timeout", "survived", "no tests")]
    return f"| {name} | {shown} | " + " | ".join(str(cell) for cell in cells) + " |"


def render(counts_by_file):
    total = Counter()
    for counts in counts_by_file.values():
        total.update(counts)
    lines = [
        "## Mutation testing",
        "",
        "| File | Score % | Killed | Timeout | Survived | No tests |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
        row("**All files**", total),
    ]
    lines.extend(row(name, counts_by_file[name]) for name in sorted(counts_by_file))
    return "\n".join(lines) + "\n"


def group_by_file(text):
    grouped = {}
    for line in text.splitlines():
        match = LINE.match(line)
        if not match:
            continue
        module = match.group(1).rsplit(".", 1)[0]
        path = module.replace(".", "/") + ".py"
        grouped.setdefault(path, Counter())[match.group(2)] += 1
    return grouped


def main():
    result = subprocess.run(
        [sys.executable, "-m", "mutmut", "results", "--all", "true"],
        capture_output=True,
        text=True,
        check=True,
    )
    print(render(group_by_file(result.stdout)), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
