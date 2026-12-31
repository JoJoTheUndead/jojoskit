"""JoJo'sKit desktop calculator — all functions, auto-generated forms, styled UI."""
import importlib
import inspect
import pkgutil
import tkinter as tk
from tkinter import ttk, messagebox

PACKAGE = "muroorkit"
TITLE = "MuroorKit"
ACCENT = "#0ea5a4" if PACKAGE == "civilkit" else "#f59e0b"
BG = "#0f172a"
CARD = "#1e293b"
TEXT = "#f1f5f9"
MUTED = "#94a3b8"


def load_functions():
    pkg = importlib.import_module(PACKAGE)
    funcs = {}
    for info in pkgutil.iter_modules(pkg.__path__):
        if info.name == "cli":
            continue
        try:
            mod = importlib.import_module(f"{PACKAGE}.{info.name}")
        except Exception:
            continue
        for name, fn in inspect.getmembers(mod, inspect.isfunction):
            if name.startswith("_") or fn.__module__ != mod.__name__:
                continue
            funcs[f"{info.name}.{name}"] = fn
    return dict(sorted(funcs.items()))


def parse(text):
    text = text.strip()
    if text == "":
        return None
    for caster in (int, float):
        try:
            return caster(text)
        except ValueError:
            pass
    if text.lower() in ("true", "false"):
        return text.lower() == "true"
    return text


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"JoJo'sKit — {TITLE} 1.0")
        self.geometry("760x720")
        self.configure(bg=BG)
        self.funcs = load_functions()
        self.entries = []
        self.current = None

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", background=BG, foreground=TEXT, font=("Segoe UI", 11))
        style.configure("Card.TFrame", background=CARD)
        style.configure("TLabel", background=BG, foreground=TEXT)
        style.configure("Card.TLabel", background=CARD, foreground=TEXT)
        style.configure("Muted.TLabel", background=BG, foreground=MUTED, font=("Segoe UI", 9))
        style.configure("Accent.TButton", background=ACCENT, foreground="#0f172a",
                        font=("Segoe UI", 12, "bold"), padding=(18, 8), borderwidth=0)
        style.map("Accent.TButton", background=[("active", ACCENT)])
        style.configure("TEntry", fieldbackground="#334155", foreground=TEXT,
                        insertcolor=TEXT, padding=6, borderwidth=0)
        style.configure("TCombobox", fieldbackground="#334155", background="#334155",
                        foreground=TEXT, arrowcolor=TEXT, padding=6, borderwidth=0)
        style.map("TCombobox",
                  fieldbackground=[("readonly", "#334155")],
                  background=[("readonly", "#334155")],
                  foreground=[("readonly", TEXT)],
                  selectbackground=[("readonly", "#334155")],
                  selectforeground=[("readonly", TEXT)])
        self.option_add("*TCombobox*Listbox.background", "#1e293b")
        self.option_add("*TCombobox*Listbox.foreground", TEXT)
        self.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
        self.option_add("*TCombobox*Listbox.selectForeground", "#0f172a")

        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=24, pady=(20, 4))
        tk.Label(header, text=f"JoJo'sKit", bg=BG, fg=ACCENT,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w")
        tk.Label(header, text=f"{TITLE} 1.0", bg=BG, fg=TEXT,
                 font=("Segoe UI", 26, "bold")).pack(anchor="w")
        tk.Label(header, text=f"{len(self.funcs)} calculators — search, pick, calculate",
                 bg=BG, fg=MUTED, font=("Segoe UI", 11)).pack(anchor="w")

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=24, pady=12)

        tk.Label(body, text="🔍 Search calculators", bg=BG, fg=MUTED,
                 font=("Segoe UI", 10)).pack(anchor="w")
        self.search = ttk.Entry(body, font=("Segoe UI", 12))
        self.search.pack(fill="x", pady=(2, 10), ipady=4)
        self.search.bind("<KeyRelease>", self.refresh)

        self.combo = ttk.Combobox(body, state="readonly", font=("Segoe UI", 12))
        self.combo.pack(fill="x", ipady=4)
        self.combo.bind("<<ComboboxSelected>>", self.build_form)

        self.card = tk.Frame(body, bg=CARD, padx=18, pady=14)
        self.card.pack(fill="x", pady=14)
        self.doc = tk.Label(self.card, text="", bg=CARD, fg=MUTED,
                            font=("Segoe UI", 10, "italic"), wraplength=640, justify="left")
        self.doc.pack(anchor="w", pady=(0, 8))
        self.form = tk.Frame(self.card, bg=CARD)
        self.form.pack(fill="x")

        ttk.Button(body, text="Calculate  →", style="Accent.TButton",
                   command=self.run).pack(pady=4)

        tk.Label(body, text="Result", bg=BG, fg=MUTED,
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(8, 2))
        self.out = tk.Text(body, height=10, bg=CARD, fg=TEXT, insertbackground=TEXT,
                           font=("Consolas", 11), relief="flat", padx=14, pady=10)
        self.out.pack(fill="both", expand=True)

        tk.Label(self, text="Preliminary screening only — verify before design use.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(pady=10)
        self.refresh()

    def refresh(self, _=None):
        q = self.search.get().lower()
        names = [n.replace("_", " ") for n in self.funcs if q in n.lower() or q in n.lower().replace("_", " ")]
        self.combo["values"] = names
        if names:
            self.combo.current(0)
            self.build_form()

    def build_form(self, _=None):
        for w in self.form.winfo_children():
            w.destroy()
        self.entries = []
        self.current = self.funcs.get(self.combo.get().replace(" ", "_"))
        if not self.current:
            return
        self.doc.config(text=(inspect.getdoc(self.current) or "").split("\n")[0])
        row = 0
        for pname, param in inspect.signature(self.current).parameters.items():
            if param.kind in (param.VAR_POSITIONAL, param.VAR_KEYWORD):
                continue
            tk.Label(self.form, text=pname.replace("_", " "), bg=CARD, fg=TEXT,
                     font=("Segoe UI", 11)).grid(row=row, column=0, sticky="w",
                                                  pady=4, padx=(0, 16))
            e = ttk.Entry(self.form, width=26, font=("Segoe UI", 11))
            if param.default is not inspect.Parameter.empty and param.default is not None:
                e.insert(0, str(param.default))
            e.grid(row=row, column=1, sticky="w", pady=4, ipady=3)
            self.entries.append((pname, e, param))
            row += 1

    def run(self):
        if not self.current:
            return
        kwargs = {}
        try:
            for pname, entry, param in self.entries:
                val = parse(entry.get())
                if val is None:
                    if param.default is inspect.Parameter.empty:
                        raise ValueError(f"{pname} is required")
                    continue
                kwargs[pname] = val
            result = self.current(**kwargs)
        except Exception as exc:
            messagebox.showerror("Check inputs", str(exc))
            return
        self.out.delete("1.0", "end")
        if isinstance(result, dict):
            self.out.insert("1.0", "\n".join(f"{k}: {v}" for k, v in result.items()))
        else:
            self.out.insert("1.0", repr(result))


if __name__ == "__main__":
    App().mainloop()
