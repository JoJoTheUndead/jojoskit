"""Generic desktop calculator: every function in the package, auto-generated forms."""
import importlib
import inspect
import pkgutil
import tkinter as tk
from tkinter import ttk, messagebox

PACKAGE = "muroorkit"
TITLE = "MuroorKit"


def load_functions():
    pkg = importlib.import_module(PACKAGE)
    funcs = {}
    for info in pkgutil.iter_modules(pkg.__path__):
        if info.name in ("cli",):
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
        self.title(f"{TITLE} — all calculators")
        self.geometry("640x640")
        self.funcs = load_functions()
        ttk.Label(self, text=f"{TITLE}: {len(self.funcs)} calculators",
                  font=("TkDefaultFont", 13, "bold"), padding=8).pack()
        self.search = ttk.Entry(self, width=50)
        self.search.pack(pady=4)
        self.search.insert(0, "")
        self.search.bind("<KeyRelease>", self.refresh)
        self.combo = ttk.Combobox(self, width=60, state="readonly")
        self.combo.pack(pady=4)
        self.combo.bind("<<ComboboxSelected>>", self.build_form)
        self.form = ttk.Frame(self, padding=10)
        self.form.pack(fill="x")
        self.entries = []
        self.current = None
        ttk.Button(self, text="Calculate", command=self.run).pack(pady=6)
        self.out = tk.Text(self, height=16, width=76)
        self.out.pack(padx=10, pady=6, fill="both", expand=True)
        ttk.Label(self, text="Preliminary screening only — verify before design use.",
                  padding=6).pack()
        self.refresh()

    def refresh(self, _=None):
        q = self.search.get().lower()
        names = [n for n in self.funcs if q in n.lower()]
        self.combo["values"] = names
        if names:
            self.combo.current(0)
            self.build_form()

    def build_form(self, _=None):
        for w in self.form.winfo_children():
            w.destroy()
        self.entries = []
        name = self.combo.get()
        self.current = self.funcs.get(name)
        if not self.current:
            return
        doc = (inspect.getdoc(self.current) or "").split("\n")[0]
        if doc:
            ttk.Label(self.form, text=doc, wraplength=580).grid(
                row=0, column=0, columnspan=2, sticky="w", pady=4)
        row = 1
        for pname, param in inspect.signature(self.current).parameters.items():
            if param.kind in (param.VAR_POSITIONAL, param.VAR_KEYWORD):
                continue
            ttk.Label(self.form, text=pname).grid(row=row, column=0, sticky="w", pady=2)
            e = ttk.Entry(self.form, width=24)
            if param.default is not inspect.Parameter.empty and param.default is not None:
                e.insert(0, str(param.default))
            e.grid(row=row, column=1, pady=2)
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
