# Smart Medical Triage Expert System

A rule-based expert system that turns reported symptoms into a triage level: **Emergency**, **Urgent**, **Moderate** or **Self care**. It uses forward chaining over a hand-written knowledge base and can explain every conclusion it reaches.

**Stack:** Python · Tkinter · forward-chaining inference (no external dependencies)

> Educational project. It is not a medical device and must not be used to make real clinical decisions.

---

## The problem

Emergency departments and clinics triage by hand: a nurse reads the reported symptoms, applies hospital protocol and assigns a priority. Writing that protocol down as explicit rules is a classic expert-system problem, and the interesting part is not the rule list but the **inference and the explanation**: a triage suggestion is only useful if a clinician can see which rules produced it.

## How it works

```
symptoms (working memory)
        │
        ▼
  match every rule whose conditions are all present
        │
        ▼
  assert the rule's conclusion as a new fact  ──►  unlocks further rules
        │                                          (this is the chain)
        ▼
  repeat until a full pass fires nothing new
        │
        ▼
  rank conclusions by severity, show the highest one + full trace
```

Two examples of real chaining in the knowledge base:

- `fever + cough` → `respiratory_infection` → with `shortness_of_breath` → **possible pneumonia (Urgent)**.
- `diarrhea + fatigue` → `dehydration_risk` → with `dizziness` → **severe dehydration (Urgent)**.

`chest_pain + shortness_of_breath` fires a single-rule **Emergency** conclusion, and every conclusion keeps the rule id and the conditions that triggered it, which is what the **Why?** button displays.

## Knowledge base

- **15 symptoms** (`knowledge_base.SYMPTOMS`): fever, cough, sore throat, runny nose, shortness of breath, chest pain, headache, dizziness, abdominal pain, nausea/vomiting, diarrhea, rash, joint pain, fatigue, blurred vision.
- **20 rules** (`knowledge_base.RULES`), each with an id, conditions, conclusion, severity and advice.
- **4 severity levels** (`knowledge_base.SEVERITY_LEVELS`) with a numeric rank used for conflict resolution.

The knowledge base is plain data, so a clinician can review or edit rules without reading engine code.

## Project structure

```
.
├── knowledge_base.py   # symptoms, severity levels, 20 rules
├── engine.py           # forward-chaining engine + explanation trace
├── main.py             # Tkinter interface
└── demo.py             # command-line demo (four built-in cases)
```

## Running it

No third-party packages are required (Tkinter ships with Python).

```bash
git clone https://github.com/mahmoudsrag/smart-medical-triage-expert-system.git
cd smart-medical-triage-expert-system

python main.py                       # desktop interface
python demo.py                       # four built-in cases, printed
python demo.py fever cough dizziness # triage your own symptom codes
```

## Design notes

- **Why forward chaining and not a decision tree?** The protocol has multi-symptom rules that combine and re-combine (a conclusion becomes an input to another rule). A chaining engine expresses that directly, and the trace falls out of the firing order.
- **Why keep the knowledge base as data?** Rules are the part a domain expert should own; separating them from the engine means the review loop does not require a programmer.
- **Conflict resolution** is severity-first: every conclusion stays listed, but the banner shows the most urgent one, because under-triage is the failure mode that matters.
- **Limitations:** the rule base is small and illustrative, there is no handling of age, medication or history, and no uncertainty. A production system would add those, plus a clinician sign-off on every rule.

## License

MIT — see [LICENSE](LICENSE).
