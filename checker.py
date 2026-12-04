"""Check for direct textual support in a policy document."""

import argparse
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re


# Split at sentence endings followed by whitespace, or at line breaks.
# Keeping internal punctuation preserves distinctions such as 1,000 and 1.000.
BOUNDARY = re.compile(r"(?<=[.!?])[^\S\r\n]+|[\r\n]+")
BULLET = re.compile(r"^(?:[-*•]|\d+[.)])\s+")


@dataclass(frozen=True)
class ClaimVerdict:
    claim: str
    verdict: str
    evidence: str | None


def sentences(text: str) -> list[str]:
    """Return sentence-sized units in their original order."""
    units = []
    for line in text.splitlines():
        line = BULLET.sub("", line.strip())
        units.extend(part for part in BOUNDARY.split(line) if part)
    return units


def normalize(sentence: str) -> str:
    """Allow cosmetic changes while preserving wording and word order."""
    return " ".join(sentence.lower().split()).removesuffix(".")


def check(reference: str, answer: str) -> list[ClaimVerdict]:
    """Return one verdict per answer unit, with the first matching policy quote."""
    evidence_by_text = {}
    for sentence in sentences(reference):
        evidence_by_text.setdefault(normalize(sentence), sentence)

    results = []
    for claim in sentences(answer):
        evidence = evidence_by_text.get(normalize(claim))
        verdict = "supported" if evidence is not None else "unsupported"
        results.append(ClaimVerdict(claim, verdict, evidence))
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path, help="UTF-8 policy text file")
    parser.add_argument("answer", type=Path, help="UTF-8 answer text file")
    args = parser.parse_args()

    try:
        reference = args.reference.read_text(encoding="utf-8")
        answer = args.answer.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        parser.error(str(error))

    print(json.dumps([asdict(result) for result in check(reference, answer)],
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
