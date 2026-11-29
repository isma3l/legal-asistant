"""Draw the development / held-out split of evals/questions.yaml (run once).

The draw is stratified by category so the 15 held-out questions keep the plan's mix
(10 everyday, 2 article_number, 1 multi_article, 2 trap). A fixed seed makes it
reproducible. The script refuses to run if any question already has a group, so the
split cannot be redrawn by accident.

Usage: uv run --with pyyaml python evals/split.py
"""

import random
import re
from pathlib import Path

import yaml

QUESTIONS_FILE = Path(__file__).parent / "questions.yaml"
SEED = 20261130
HELD_OUT_PER_CATEGORY = {
    "everyday": 10,
    "article_number": 2,
    "multi_article": 1,
    "trap": 2,
}


def draw_held_out(questions: list[dict]) -> set[str]:
    rng = random.Random(SEED)
    held_out: set[str] = set()
    for category, count in HELD_OUT_PER_CATEGORY.items():
        ids = sorted(q["id"] for q in questions if q["category"] == category)
        held_out.update(rng.sample(ids, count))
    return held_out


def write_groups(text: str, held_out: set[str]) -> str:
    """Replace each `group: null` with its group, keeping the rest of the file as is."""
    current_id = None
    lines = []
    for line in text.split("\n"):
        match = re.match(r"  - id: (\S+)", line)
        if match:
            current_id = match.group(1)
        if line.strip() == "group: null" and current_id is not None:
            group = "held_out" if current_id in held_out else "development"
            line = line.replace("null", group)
        lines.append(line)
    return "\n".join(lines)


def main() -> None:
    text = QUESTIONS_FILE.read_text()
    questions = yaml.safe_load(text)["questions"]
    if any(q["group"] is not None for q in questions):
        raise SystemExit("Groups already assigned. The split is fixed; not redrawing.")
    held_out = draw_held_out(questions)
    QUESTIONS_FILE.write_text(write_groups(text, held_out))
    print(f"held_out ({len(held_out)}): {sorted(held_out)}")


if __name__ == "__main__":
    main()
