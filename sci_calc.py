#!/usr/bin/env python3
"""
Scientific calculator with editable, persistent history.

- Click any history entry to load its equation back into the input,
  edit it, and press Enter (or =) to recalculate. The edited equation
  is added as a new history entry; the original is kept.
- History is saved to ~/.sci_calc_history.json and survives restarts.
- All maths is done with mpmath at 50 significant digits internally,
  displayed to 20 significant digits.

Requires: Python 3.8+ and mpmath  ->  pip install mpmath
"""

import json
import re
import sys
from pathlib import Path

__version__ = "1.0.0"

try:
    from mpmath import mp, mpf, mpc, sin, cos, tan, asin, acos, atan, \
        sinh, cosh, tanh, log, log10, sqrt, exp, factorial, floor, ceil, \
        fabs, pi, e, power, radians, degrees, nstr
except ImportError:
    print("This calculator needs the mpmath library.\n"
          "Install it with:  pip install mpmath")
    sys.exit(1)

# ---------------------------------------------------------------- precision
mp.dps = 50           # internal working precision (significant digits)
DISPLAY_DIGITS = 20   # digits shown in results

HISTORY_FILE = Path.home() / ".sci_calc_history.json"


# ================================================================ engine
class CalcEngine:
    """Safely evaluates calculator expressions with mpmath."""

    # tokens allowed in an expression, checked before eval
    _ALLOWED = re.compile(
        r"^([0-9.\s+\-*/%(),^!]|ans|pi|e(?![a-z])|"
        r"sin|cos|tan|asin|acos|atan|sinh|cosh|tanh|"
        r"ln|log|sqrt|exp|abs|floor|ceil|fact|mod)+$",
        re.IGNORECASE,
    )

    def __init__(self):
        self.ans = mpf(0)
        self.degrees_mode = True

    # ---- angle-aware trig wrappers
    def _trig(self, fn):
        def wrapped(x):
            return fn(radians(x)) if self.degrees_mode else fn(x)
        return wrapped

    def _atrig(self, fn):
        def wrapped(x):
            r = fn(x)
            return degrees(r) if self.degrees_mode else r
        return wrapped

    def _namespace(self):
        return {
            "__builtins__": {},
            "sin": self._trig(sin), "cos": self._trig(cos), "tan": self._trig(tan),
            "asin": self._atrig(asin), "acos": self._atrig(acos), "atan": self._atrig(atan),
            "sinh": sinh, "cosh": cosh, "tanh": tanh,
            "ln": log, "log": log10, "sqrt": sqrt, "exp": exp,
            "abs": fabs, "floor": floor, "ceil": ceil,
            "fact": factorial, "mod": lambda a, b: mpf(a) % mpf(b),
            "pi": pi, "e": e, "ans": self.ans,
            "mpf": mpf,
        }

    def _preprocess(self, expr: str) -> str:
        s = expr.strip().lower()
        s = s.replace("×", "*").replace("÷", "/").replace("−", "-")
        if not s:
            raise ValueError("Empty expression")
        if not self._ALLOWED.match(s):
            raise ValueError("Expression contains invalid characters")
        # power operator
        s = s.replace("^", "**")
        # factorial:  5! or (...)!  ->  fact(...)
        while "!" in s:
            idx = s.index("!")
            j = idx - 1
            if j < 0:
                raise ValueError("Misplaced '!'")
            if s[j] == ")":
                depth, k = 0, j
                while k >= 0:
                    if s[k] == ")":
                        depth += 1
                    elif s[k] == "(":
                        depth -= 1
                        if depth == 0:
                            break
                    k -= 1
                if depth != 0:
                    raise ValueError("Unbalanced parentheses before '!'")
                start = k
            else:
                k = j
                while k >= 0 and (s[k].isdigit() or s[k] == "."):
                    k -= 1
                start = k + 1
                if start > j:
                    raise ValueError("Misplaced '!'")
            s = s[:start] + "fact(" + s[start:idx] + ")" + s[idx + 1:]
        # wrap numeric literals in mpf('...') so precision is never lost
        s = re.sub(
            r"(?<![\w.])(\d+\.?\d*|\.\d+)(?![\w.])",
            lambda m: "mpf('" + m.group(1) + "')",
            s,
        )
        return s

    def evaluate(self, expr: str):
        code = self._preprocess(expr)
        try:
            result = eval(code, self._namespace())  # namespace is sandboxed
        except ZeroDivisionError:
            raise ValueError("Division by zero")
        except (SyntaxError, TypeError, NameError):
            raise ValueError("Invalid expression")
        if isinstance(result, mpc):
            if abs(result.imag) < mpf(10) ** (-mp.dps + 5):
                result = result.real
            else:
                raise ValueError("Result is complex")
        result = mpf(result)
        self.ans = result
        return result

    @staticmethod
    def fmt(value) -> str:
        """Format to DISPLAY_DIGITS significant digits, trimming zeros."""
        s = nstr(value, DISPLAY_DIGITS, strip_zeros=True)
        if s.endswith(".0"):
            s = s[:-2]
        return s


# ================================================================ theme
class T:
    bg        = "#14151c"   # window
    panel     = "#1b1d27"   # panels
    display   = "#0f1016"   # display well
    entry_fg  = "#8b93a7"   # expression text
    result_fg = "#eaf0ff"   # result text
    key       = "#232633"   # digit keys
    key_fg    = "#eaf0ff"
    fn        = "#1b1d27"   # function keys
    fn_fg     = "#9aa3b8"
    op        = "#2a2e40"   # operator keys
    op_fg     = "#7fb4ff"
    accent    = "#e8734a"   # equals / highlights
    accent_hi = "#f08a63"
    hover     = "#313548"
    hist_bg   = "#171922"
    hist_fg   = "#c8cfdf"
    hist_res  = "#7fb4ff"
    sel       = "#2f3a55"
    err       = "#ff7b72"
    dim       = "#5c6377"


# ================================================================ GUI
def run_gui():
    import tkinter as tk
    from tkinter import font as tkfont, messagebox

    engine = CalcEngine()

    # ---------- history persistence
    def load_history():
        try:
            return json.loads(HISTORY_FILE.read_text())
        except (OSError, json.JSONDecodeError):
            return []

    def save_history():
        try:
            HISTORY_FILE.write_text(json.dumps(history, indent=1))
        except OSError:
            pass

    history = load_history()  # list of {"expr": str, "result": str}

    # ---------- window
    root = tk.Tk()
    root.title(f"Scientific Calculator {__version__}")
    root.configure(bg=T.bg)
    root.minsize(880, 560)

    family = "Consolas" if sys.platform == "win32" else "Menlo"
    f_key   = tkfont.Font(family=family, size=13)
    f_entry = tkfont.Font(family=family, size=15)
    f_res   = tkfont.Font(family=family, size=22, weight="bold")
    f_small = tkfont.Font(family=family, size=10)
    f_hist  = tkfont.Font(family=family, size=12)

    left = tk.Frame(root, bg=T.bg, padx=14, pady=14)
    left.pack(side="left", fill="both")
    right = tk.Frame(root, bg=T.panel, padx=14, pady=14)
    right.pack(side="right", fill="both", expand=True)

    # ---------- display
    display = tk.Frame(left, bg=T.display, padx=12, pady=10)
    display.pack(fill="x", pady=(0, 12))

    deg_var = tk.StringVar(value="DEG")
    tk.Label(display, textvariable=deg_var, font=f_small,
             bg=T.display, fg=T.dim, anchor="w").pack(fill="x")

    expr_var = tk.StringVar()
    entry = tk.Entry(display, textvariable=expr_var, font=f_entry,
                     justify="right", bd=0, bg=T.display, fg=T.entry_fg,
                     insertbackground=T.accent, highlightthickness=0)
    entry.pack(fill="x", pady=(2, 4))
    entry.focus_set()

    result_var = tk.StringVar(value="0")
    result_lbl = tk.Entry(display, textvariable=result_var, font=f_res,
                          justify="right", bd=0, bg=T.display, fg=T.result_fg,
                          readonlybackground=T.display, relief="flat",
                          highlightthickness=0, insertwidth=0,
                          selectbackground=T.sel, selectforeground=T.result_fg,
                          state="readonly")
    result_lbl.pack(fill="x")

    # ---------- history panel
    tk.Label(right, text="HISTORY", font=f_small, bg=T.panel,
             fg=T.dim, anchor="w").pack(fill="x")
    tk.Label(right, text="click to load & edit  ·  right-click or Delete to remove",
             font=f_small, bg=T.panel, fg=T.dim, anchor="w").pack(fill="x", pady=(0, 6))

    hist_frame = tk.Frame(right, bg=T.hist_bg)
    hist_frame.pack(fill="both", expand=True)
    scrollbar = tk.Scrollbar(hist_frame, troughcolor=T.hist_bg,
                             bg=T.panel, activebackground=T.hover, bd=0)
    scrollbar.pack(side="right", fill="y")
    listbox = tk.Listbox(hist_frame, font=f_hist, bd=0,
                         bg=T.hist_bg, fg=T.hist_fg,
                         selectbackground=T.sel, selectforeground=T.result_fg,
                         highlightthickness=0, activestyle="none",
                         yscrollcommand=scrollbar.set)
    listbox.pack(side="left", fill="both", expand=True, padx=6, pady=6)
    scrollbar.config(command=listbox.yview)

    def refresh_history():
        listbox.delete(0, "end")
        for i, item in enumerate(history):
            listbox.insert("end", f" {item['expr']}  =  {item['result']}")
            if i % 2:
                listbox.itemconfig(i, bg="#1c1f2b")
        listbox.see("end")

    def on_history_click(_event):
        sel = listbox.curselection()
        if sel:
            expr_var.set(history[sel[0]]["expr"])

            def grab_focus():
                entry.focus_set()
                entry.icursor("end")

            # deferred: Listbox's own <Button-1> binding grabs focus
            # right after this event handler returns, so focus_set()
            # here would just get overridden without the after_idle
            root.after_idle(grab_focus)

    listbox.bind("<<ListboxSelect>>", on_history_click)

    def delete_history_item(index):
        if 0 <= index < len(history):
            del history[index]
            save_history()
            refresh_history()

    def delete_selected(_event=None):
        sel = listbox.curselection()
        if sel:
            delete_history_item(sel[0])

    listbox.bind("<Delete>", delete_selected)
    listbox.bind("<BackSpace>", delete_selected)

    hist_menu = tk.Menu(listbox, tearoff=0, bg=T.panel, fg=T.hist_fg,
                        activebackground=T.sel, activeforeground=T.result_fg,
                        bd=0)
    hist_menu.add_command(label="Delete entry")

    def show_history_menu(event):
        index = listbox.nearest(event.y)
        if index < 0 or index >= len(history):
            return
        hist_menu.entryconfig(0, command=lambda i=index: delete_history_item(i))
        hist_menu.tk_popup(event.x_root, event.y_root)

    listbox.bind("<Button-3>", show_history_menu)

    def clear_history():
        if messagebox.askyesno("Clear history", "Delete all history entries?"):
            history.clear()
            save_history()
            refresh_history()

    # ---------- flat button factory with hover
    def make_btn(parent, label, cmd, bg, fg, hover_bg, font=None, width=6):
        b = tk.Label(parent, text=label, font=font or f_key, width=width,
                     bg=bg, fg=fg, pady=9, cursor="hand2")
        b.bind("<Button-1>", lambda _e: cmd())
        b.bind("<Enter>", lambda _e: b.config(bg=hover_bg))
        b.bind("<Leave>", lambda _e: b.config(bg=bg))
        return b

    clear_btn = make_btn(right, "clear history", clear_history,
                         T.panel, T.dim, T.hover, font=f_small, width=14)
    clear_btn.pack(anchor="e", pady=(8, 0))

    # ---------- evaluation
    def calculate(_event=None):
        expr = expr_var.get().strip()
        if not expr:
            return
        try:
            value = engine.evaluate(expr)
            shown = engine.fmt(value)
            result_lbl.config(fg=T.result_fg)
            result_var.set(shown)
            history.append({"expr": expr, "result": shown})
            save_history()
            refresh_history()
        except ValueError as err:
            result_lbl.config(fg=T.err)
            result_var.set(str(err))

    entry.bind("<Return>", calculate)

    # ---------- key actions
    def press(text):
        entry.insert("insert", text)
        entry.focus_set()

    def backspace():
        pos = entry.index("insert")
        if pos:
            entry.delete(pos - 1)
        entry.focus_set()

    def clear_entry():
        expr_var.set("")
        result_lbl.config(fg=T.result_fg)
        result_var.set("0")
        entry.focus_set()

    def toggle_mode():
        engine.degrees_mode = not engine.degrees_mode
        deg_var.set("DEG" if engine.degrees_mode else "RAD")

    # ---------- keypad
    # style tags: d=digit, f=function, o=operator, a=accent, m=mode
    layout = [
        [("sin(", "f"), ("cos(", "f"), ("tan(", "f"), ("ln(", "f"), ("log(", "f")],
        [("asin(", "f"), ("acos(", "f"), ("atan(", "f"), ("exp(", "f"), ("sqrt(", "f")],
        [("sinh(", "f"), ("cosh(", "f"), ("tanh(", "f"), ("abs(", "f"), ("mod(", "f")],
        [("pi", "o"), ("e", "o"), ("ans", "o"), ("(", "o"), (")", "o")],
        [("7", "d"), ("8", "d"), ("9", "d"), ("÷", "o"), ("^", "o")],
        [("4", "d"), ("5", "d"), ("6", "d"), ("×", "o"), ("!", "o")],
        [("1", "d"), ("2", "d"), ("3", "d"), ("−", "o"), ("floor(", "f")],
        [("0", "d"), (".", "d"), (",", "d"), ("+", "o"), ("ceil(", "f")],
    ]
    insert_as = {"÷": "/", "×": "*", "−": "-"}
    styles = {
        "d": (T.key, T.key_fg, T.hover),
        "f": (T.fn, T.fn_fg, T.hover),
        "o": (T.op, T.op_fg, T.hover),
    }

    grid = tk.Frame(left, bg=T.bg)
    grid.pack(fill="both", expand=True)
    for r, row in enumerate(layout):
        grid.rowconfigure(r, weight=1)
        for c, (label, tag) in enumerate(row):
            grid.columnconfigure(c, weight=1)
            bg, fg, hv = styles[tag]
            text = insert_as.get(label, label)
            b = make_btn(grid, label, lambda t=text: press(t), bg, fg, hv)
            b.grid(row=r, column=c, sticky="nsew", padx=2, pady=2)

    bottom = tk.Frame(left, bg=T.bg)
    bottom.pack(fill="x", pady=(6, 0))
    make_btn(bottom, "DEG/RAD", toggle_mode, T.op, T.op_fg, T.hover,
             width=8).pack(side="left", padx=2)
    make_btn(bottom, "C", clear_entry, T.op, T.err, T.hover
             ).pack(side="left", padx=2)
    make_btn(bottom, "⌫", backspace, T.op, T.op_fg, T.hover
             ).pack(side="left", padx=2)
    eq = make_btn(bottom, "=", calculate, T.accent, "#ffffff", T.accent_hi,
                  width=14)
    eq.pack(side="left", fill="x", expand=True, padx=2)

    refresh_history()
    root.mainloop()


if __name__ == "__main__":
    run_gui()
