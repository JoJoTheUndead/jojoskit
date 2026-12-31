"""FahadKit desktop app: CivilKit + MuroorKit calculators in one window."""
import tkinter as tk
from tkinter import ttk, messagebox

from civilkit import beams, retaining
from muroorkit import mosque, uturn


def fmt(d):
    if isinstance(d, dict):
        return "\n".join(f"{k}: {v}" for k, v in d.items())
    return str(d)


class Calc(ttk.Frame):
    """Simple form: list of (label, default), function(values) -> result."""

    def __init__(self, parent, fields, func):
        super().__init__(parent, padding=12)
        self.entries = []
        for i, (label, default) in enumerate(fields):
            ttk.Label(self, text=label).grid(row=i, column=0, sticky="w", pady=3)
            e = ttk.Entry(self, width=18)
            e.insert(0, str(default))
            e.grid(row=i, column=1, pady=3)
            self.entries.append(e)
        ttk.Button(self, text="Calculate", command=lambda: self.run(func)).grid(
            row=len(fields), column=0, columnspan=2, pady=8)
        self.out = tk.Text(self, height=12, width=52)
        self.out.grid(row=len(fields) + 1, column=0, columnspan=2)

    def run(self, func):
        try:
            vals = [float(e.get()) for e in self.entries]
            result = fmt(func(*vals))
        except Exception as exc:  # show user-friendly error
            messagebox.showerror("Check inputs", str(exc))
            return
        self.out.delete("1.0", "end")
        self.out.insert("1.0", result)


def main():
    root = tk.Tk()
    root.title("FahadKit — CivilKit + MuroorKit")
    root.geometry("520x560")
    nb = ttk.Notebook(root)
    nb.pack(fill="both", expand=True)

    nb.add(Calc(nb, [("Wall height (m)", 3), ("Base width (m)", 2.5),
                     ("Wall weight (kN/m)", 180), ("Soil unit weight (kN/m3)", 18),
                     ("Friction angle phi (deg)", 30)],
                lambda h, b, w, g, p: retaining.gravity_wall_stability(h, b, w, g, p)),
           text="Retaining wall")
    nb.add(Calc(nb, [("UDL w (kN/m)", 10), ("Span L (m)", 6)],
                lambda w, l: beams.simply_supported_udl(w, l)),
           text="Beam UDL")
    nb.add(Calc(nb, [("Through volume (veh/h)", 2400), ("U-turn volume (veh/h)", 400)],
                lambda a, b: uturn.compare(a, b)),
           text="Median U-turn")
    nb.add(Calc(nb, [("Mosque capacity (worshippers)", 1000)],
                lambda c: mosque.friday_peak(c)),
           text="Mosque Friday peak")

    ttk.Label(root, text="Preliminary screening only — verify before design use.",
              padding=6).pack()
    root.mainloop()


if __name__ == "__main__":
    main()
