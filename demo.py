"""Run the triage engine on a few sample cases from the command line.

Usage:
    python demo.py                       # runs the built-in cases
    python demo.py fever cough dizziness # triage your own symptom codes
"""
from __future__ import annotations

import sys

from engine import TriageEngine
from knowledge_base import SEVERITY_LEVELS, SYMPTOMS

CASES = {
    "cold": ["sore_throat", "runny_nose", "headache"],
    "pneumonia chain": ["fever", "cough", "shortness_of_breath"],
    "cardiac": ["chest_pain", "shortness_of_breath", "nausea_vomiting"],
    "dehydration chain": ["diarrhea", "fatigue", "dizziness"],
}


def show(name: str, symptoms: list[str]) -> None:
    result = TriageEngine().run(symptoms)
    print("=" * 70)
    print(f"Case: {name}  ({', '.join(symptoms)})")
    print("-" * 70)
    print(result.summary())
    print()
    print(result.explain())
    print()


def main() -> None:
    args = sys.argv[1:]
    if args:
        unknown = [a for a in args if a not in SYMPTOMS]
        if unknown:
            print(f"Unknown symptom code(s): {', '.join(unknown)}")
            print("Valid codes: " + ", ".join(sorted(SYMPTOMS)))
            raise SystemExit(1)
        show("custom", args)
        return
    for name, symptoms in CASES.items():
        show(name, symptoms)


if __name__ == "__main__":
    main()
