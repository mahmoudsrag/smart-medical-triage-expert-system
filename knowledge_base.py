"""Knowledge base for the medical triage expert system.

The knowledge base is deliberately data, not code: symptoms, severity levels
and rules are plain dictionaries so they can be reviewed (and edited) by a
clinician without touching the inference engine.

This is an educational demo, not a medical device.
"""
from __future__ import annotations

# --- Symptoms the patient can report -------------------------------------
# code -> human readable label
SYMPTOMS: dict[str, str] = {
    "fever": "Fever (38 C or higher)",
    "cough": "Cough",
    "sore_throat": "Sore throat",
    "runny_nose": "Runny or blocked nose",
    "shortness_of_breath": "Shortness of breath",
    "chest_pain": "Chest pain or pressure",
    "headache": "Headache",
    "dizziness": "Dizziness or fainting",
    "abdominal_pain": "Abdominal pain",
    "nausea_vomiting": "Nausea or vomiting",
    "diarrhea": "Diarrhea",
    "rash": "Skin rash",
    "joint_pain": "Joint pain",
    "fatigue": "Unusual fatigue",
    "blurred_vision": "Blurred vision",
}

# --- Severity levels ------------------------------------------------------
# Ordered from most to least urgent. `rank` is used for conflict resolution.
SEVERITY_LEVELS: dict[str, dict] = {
    "EMERGENCY": {
        "rank": 4,
        "label": "Emergency",
        "advice": "Call emergency services or go to the nearest emergency department now.",
    },
    "URGENT": {
        "rank": 3,
        "label": "Urgent",
        "advice": "See a doctor today, or go to an urgent care clinic.",
    },
    "MODERATE": {
        "rank": 2,
        "label": "Moderate",
        "advice": "Book an appointment with a doctor in the next day or two.",
    },
    "SELF_CARE": {
        "rank": 1,
        "label": "Self care",
        "advice": "Rest, fluids and over-the-counter relief; see a doctor if it gets worse.",
    },
}

# --- Rules ---------------------------------------------------------------
# Each rule:
#   id         stable identifier used in the explanation trace
#   if_all     symptom codes (or derived facts) that must all be present
#   then       fact asserted when the rule fires
#   diagnosis  short human readable conclusion
#   severity   key of SEVERITY_LEVELS
#   advice     optional extra guidance for this conclusion
RULES: list[dict] = [
    {
        "id": "R01",
        "if_all": ["chest_pain", "shortness_of_breath"],
        "then": "cardiac_emergency",
        "diagnosis": "Possible cardiac event (chest pain with breathlessness)",
        "severity": "EMERGENCY",
    },
    {
        "id": "R02",
        "if_all": ["shortness_of_breath", "dizziness"],
        "then": "hypoxia_risk",
        "diagnosis": "Breathing difficulty with dizziness - low oxygen risk",
        "severity": "EMERGENCY",
    },
    {
        "id": "R03",
        "if_all": ["fever", "cough"],
        "then": "respiratory_infection",
        "diagnosis": "Respiratory infection (fever with cough)",
        "severity": "MODERATE",
    },
    {
        "id": "R04",
        "if_all": ["respiratory_infection", "shortness_of_breath"],
        "then": "possible_pneumonia",
        "diagnosis": "Possible pneumonia - respiratory infection with breathlessness",
        "severity": "URGENT",
    },
    {
        "id": "R05",
        "if_all": ["fever", "rash"],
        "then": "febrile_rash_illness",
        "diagnosis": "Febrile illness with rash",
        "severity": "URGENT",
        "advice": "A fever with a rash needs same-day assessment.",
    },
    {
        "id": "R06",
        "if_all": ["sore_throat", "runny_nose"],
        "then": "common_cold",
        "diagnosis": "Common cold (upper respiratory infection)",
        "severity": "SELF_CARE",
    },
    {
        "id": "R07",
        "if_all": ["sore_throat", "fever"],
        "then": "pharyngitis",
        "diagnosis": "Possible throat infection (pharyngitis)",
        "severity": "MODERATE",
    },
    {
        "id": "R08",
        "if_all": ["headache", "blurred_vision"],
        "then": "neuro_visual_flag",
        "diagnosis": "Headache with visual disturbance",
        "severity": "URGENT",
    },
    {
        "id": "R09",
        "if_all": ["headache", "fever"],
        "then": "febrile_headache",
        "diagnosis": "Fever with headache",
        "severity": "MODERATE",
    },
    {
        "id": "R10",
        "if_all": ["abdominal_pain", "nausea_vomiting"],
        "then": "acute_abdomen",
        "diagnosis": "Abdominal pain with vomiting",
        "severity": "URGENT",
    },
    {
        "id": "R11",
        "if_all": ["abdominal_pain", "diarrhea"],
        "then": "gastroenteritis",
        "diagnosis": "Gastroenteritis (abdominal pain with diarrhea)",
        "severity": "MODERATE",
    },
    {
        "id": "R12",
        "if_all": ["diarrhea", "fatigue"],
        "then": "dehydration_risk",
        "diagnosis": "Diarrhea with fatigue - dehydration risk",
        "severity": "MODERATE",
        "advice": "Drink oral rehydration solution and watch for dizziness.",
    },
    {
        "id": "R13",
        "if_all": ["joint_pain", "rash"],
        "then": "inflammatory_joint_rash",
        "diagnosis": "Joint pain with rash - possible inflammatory cause",
        "severity": "URGENT",
    },
    {
        "id": "R14",
        "if_all": ["fever", "fatigue"],
        "then": "systemic_infection",
        "diagnosis": "Systemic infection (fever with marked fatigue)",
        "severity": "MODERATE",
    },
    {
        "id": "R15",
        "if_all": ["dizziness", "nausea_vomiting"],
        "then": "vestibular_or_hypotension",
        "diagnosis": "Dizziness with nausea - vestibular or low blood pressure",
        "severity": "MODERATE",
    },
    {
        "id": "R16",
        "if_all": ["dehydration_risk", "dizziness"],
        "then": "severe_dehydration",
        "diagnosis": "Possible severe dehydration",
        "severity": "URGENT",
    },
    {
        "id": "R17",
        "if_all": ["cough", "fatigue"],
        "then": "chronic_cough_flag",
        "diagnosis": "Persistent cough with fatigue",
        "severity": "MODERATE",
        "advice": "If the cough lasts more than three weeks, ask for a chest assessment.",
    },
    {
        "id": "R18",
        "if_all": ["runny_nose", "headache"],
        "then": "viral_uri",
        "diagnosis": "Viral upper respiratory infection",
        "severity": "SELF_CARE",
    },
    {
        "id": "R19",
        "if_all": ["fever", "nausea_vomiting", "abdominal_pain"],
        "then": "possible_appendicitis_or_infection",
        "diagnosis": "Fever, vomiting and abdominal pain - possible serious abdominal infection",
        "severity": "EMERGENCY",
    },
    {
        "id": "R20",
        "if_all": ["chest_pain", "nausea_vomiting"],
        "then": "atypical_cardiac",
        "diagnosis": "Chest pain with nausea - possible atypical cardiac presentation",
        "severity": "EMERGENCY",
    },
]
