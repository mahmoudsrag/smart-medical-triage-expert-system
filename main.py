"""Tkinter front end for the medical triage expert system.

Run:
    python main.py
"""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from engine import TriageEngine, TriageResult
from knowledge_base import SEVERITY_LEVELS, SYMPTOMS

SEVERITY_COLORS = {
    "EMERGENCY": "#b3261e",
    "URGENT": "#c05a00",
    "MODERATE": "#8a6d00",
    "SELF_CARE": "#1b5e20",
}


class TriageApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Medical Triage Expert System")
        self.geometry("880x640")
        self.minsize(760, 560)

        self.engine = TriageEngine()
        self.vars: dict[str, tk.BooleanVar] = {
            code: tk.BooleanVar(value=False) for code in SYMPTOMS
        }
        self.result: TriageResult | None = None

        self._build_layout()

    # ------------------------------------------------------------------ UI
    def _build_layout(self) -> None:
        header = ttk.Frame(self, padding=(16, 12))
        header.pack(fill="x")
        ttk.Label(
            header,
            text="Medical Triage Expert System",
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w")
        ttk.Label(
            header,
            text="Select the symptoms the patient reports, then run the triage. "
            "Educational demo - not a substitute for medical advice.",
            wraplength=820,
        ).pack(anchor="w", pady=(4, 0))

        body = ttk.Frame(self, padding=(16, 0))
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)

        # Symptoms
        symptoms_frame = ttk.LabelFrame(body, text="Symptoms", padding=10)
        symptoms_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=8)
        for index, (code, label) in enumerate(SYMPTOMS.items()):
            ttk.Checkbutton(
                symptoms_frame, text=label, variable=self.vars[code]
            ).grid(row=index, column=0, sticky="w", pady=2)

        # Result panel
        result_frame = ttk.LabelFrame(body, text="Result", padding=10)
        result_frame.grid(row=0, column=1, sticky="nsew", pady=8)
        result_frame.rowconfigure(1, weight=1)
        result_frame.columnconfigure(0, weight=1)

        self.level_label = tk.Label(
            result_frame, text="No triage run yet", font=("Segoe UI", 12, "bold")
        )
        self.level_label.grid(row=0, column=0, sticky="w")

        self.output = tk.Text(result_frame, wrap="word", height=18, width=48)
        self.output.grid(row=1, column=0, sticky="nsew", pady=(8, 8))
        self.output.configure(state="disabled")

        # Buttons
        buttons = ttk.Frame(self, padding=(16, 0, 16, 16))
        buttons.pack(fill="x")
        ttk.Button(buttons, text="Run triage", command=self.run_triage).pack(
            side="left"
        )
        ttk.Button(buttons, text="Why?", command=self.show_why).pack(
            side="left", padx=8
        )
        ttk.Button(buttons, text="Clear", command=self.clear).pack(side="left")

    # -------------------------------------------------------------- actions
    def selected_symptoms(self) -> list[str]:
        return [code for code, var in self.vars.items() if var.get()]

    def run_triage(self) -> None:
        symptoms = self.selected_symptoms()
        if not symptoms:
            messagebox.showinfo(
                "No symptoms", "Select at least one symptom before running the triage."
            )
            return

        self.result = self.engine.run(symptoms)
        level = SEVERITY_LEVELS[self.result.severity]
        self.level_label.configure(
            text=f"{level['label'].upper()} - {level['advice']}",
            fg=SEVERITY_COLORS[self.result.severity],
        )

        lines = [self.result.summary(), ""]
        if self.result.conclusions:
            lines.append("Conclusions found:")
            for conclusion in self.result.conclusions:
                lines.append(
                    f"  - [{SEVERITY_LEVELS[conclusion.severity]['label']}] "
                    f"{conclusion.diagnosis} (rule {conclusion.rule_id})"
                )
        else:
            lines.append("No rule matched the selected symptoms.")
        self._write("\n".join(lines))

    def show_why(self) -> None:
        if self.result is None:
            messagebox.showinfo("Why?", "Run the triage first.")
            return
        self._write(self.result.explain())

    def clear(self) -> None:
        for var in self.vars.values():
            var.set(False)
        self.result = None
        self.level_label.configure(text="No triage run yet", fg="black")
        self._write("")

    def _write(self, text: str) -> None:
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", text)
        self.output.configure(state="disabled")


if __name__ == "__main__":
    TriageApp().mainloop()
