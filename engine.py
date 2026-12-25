"""Forward-chaining inference engine for the triage expert system.

How it works
------------
1. The patient's reported symptoms are loaded into working memory.
2. The engine loops over the rule base. A rule fires when every condition in
   its `if_all` list is present in working memory.
3. A fired rule asserts its `then` fact, which can unlock other rules in the
   next pass. This is what makes the inference a chain rather than a lookup.
4. The loop stops when a full pass fires nothing new.
5. Conclusions are ranked by severity; the highest severity wins the summary
   while every conclusion stays visible in the explanation.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from knowledge_base import RULES, SEVERITY_LEVELS


@dataclass
class Conclusion:
    """One diagnosis produced by a fired rule."""

    rule_id: str
    diagnosis: str
    severity: str
    advice: str
    because: list[str] = field(default_factory=list)

    @property
    def rank(self) -> int:
        return SEVERITY_LEVELS[self.severity]["rank"]


@dataclass
class TriageResult:
    """Everything the UI needs to present one triage run."""

    symptoms: list[str]
    conclusions: list[Conclusion]
    trace: list[str]

    @property
    def top(self) -> Conclusion | None:
        if not self.conclusions:
            return None
        return max(self.conclusions, key=lambda c: (c.rank, -len(c.because)))

    @property
    def severity(self) -> str:
        return self.top.severity if self.top else "SELF_CARE"

    def summary(self) -> str:
        if not self.conclusions:
            return (
                "No rule in the knowledge base matched these symptoms. "
                "If you feel unwell, contact a doctor."
            )
        level = SEVERITY_LEVELS[self.severity]
        return (
            f"Triage level: {level['label'].upper()} - {level['advice']}\n"
            f"Most likely: {self.top.diagnosis}"
        )

    def explain(self) -> str:
        """Human readable 'Why?' text: the chain of fired rules."""
        if not self.trace:
            return "No rules fired, so there is nothing to explain."
        lines = ["Why this result:", ""]
        lines.extend(f"  {i}. {step}" for i, step in enumerate(self.trace, start=1))
        return "\n".join(lines)


class TriageEngine:
    """Stateless engine: call `run()` with a set of symptom codes."""

    def __init__(self, rules: list[dict] | None = None) -> None:
        self.rules = rules if rules is not None else RULES

    def run(self, symptoms: list[str]) -> TriageResult:
        known = {s for s in symptoms}
        working_memory: set[str] = set(known)
        fired: set[str] = set()
        conclusions: list[Conclusion] = []
        trace: list[str] = []

        changed = True
        while changed:
            changed = False
            for rule in self.rules:
                rule_id = rule["id"]
                if rule_id in fired:
                    continue
                conditions = rule["if_all"]
                if all(condition in working_memory for condition in conditions):
                    fired.add(rule_id)
                    working_memory.add(rule["then"])
                    conclusions.append(
                        Conclusion(
                            rule_id=rule_id,
                            diagnosis=rule["diagnosis"],
                            severity=rule["severity"],
                            advice=rule.get(
                                "advice", SEVERITY_LEVELS[rule["severity"]]["advice"]
                            ),
                            because=list(conditions),
                        )
                    )
                    trace.append(
                        f"Rule {rule_id} fired: {', '.join(conditions)} "
                        f"=> {rule['diagnosis']} [{SEVERITY_LEVELS[rule['severity']]['label']}]"
                    )
                    changed = True

        conclusions.sort(key=lambda c: c.rank, reverse=True)
        return TriageResult(symptoms=sorted(known), conclusions=conclusions, trace=trace)


if __name__ == "__main__":  # tiny smoke test
    result = TriageEngine().run(["fever", "cough", "shortness_of_breath"])
    print(result.summary())
    print()
    print(result.explain())
