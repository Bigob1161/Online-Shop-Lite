# dialogs.py – вспомогательные окна и элементы окон (формы ввода, выбор из списка, списки, кнопки)
import tkinter as tk
from tkinter import messagebox


FONT = ("Arial", 11)
TITLE = ("Arial", 15, "bold")


def form(root, title, fields, button="OK"):
    win = tk.Toplevel(root)
    win.title(title)
    win.resizable(False, False)
    win.transient(root)
    tk.Label(win, text=title, font=TITLE).grid(row=0, column=0, columnspan=2, pady=10, padx=20)
    entries = []
    for i, (caption, value, hidden) in enumerate(fields):
        tk.Label(win, text=caption + ":", font=FONT).grid(row=i + 1, column=0, sticky="e", padx=10, pady=4)
        entry = tk.Entry(win, font=FONT, width=32, show="*" if hidden else "")
        entry.insert(0, value)
        entry.grid(row=i + 1, column=1, padx=10, pady=4)
        entries.append(entry)
    result = []

    def ok():
        result.extend(e.get().strip() for e in entries)
        win.destroy()

    frame = tk.Frame(win)
    frame.grid(row=len(fields) + 1, column=0, columnspan=2, pady=12)
    tk.Button(frame, text=button, font=FONT, width=14, command=ok).pack(side=tk.LEFT, padx=5)
    tk.Button(frame, text="Выйти", font=FONT, width=14, command=win.destroy).pack(side=tk.LEFT, padx=5)
    if entries:
        entries[0].focus()
    win.bind("<Return>", lambda e: ok())
    win.grab_set()
    root.wait_window(win)
    return result or None


def choose(root, title, text, options):
    win = tk.Toplevel(root)
    win.title(title)
    win.resizable(False, False)
    win.transient(root)
    tk.Label(win, text=text, font=FONT, justify=tk.LEFT, wraplength=420).pack(padx=20, pady=10, anchor="w")
    var = tk.IntVar(value=0)
    for i, option in enumerate(options):
        tk.Radiobutton(win, text=option, variable=var, value=i, font=FONT).pack(anchor="w", padx=30)
    result = []

    def ok():
        result.append(var.get())
        win.destroy()

    frame = tk.Frame(win)
    frame.pack(pady=12)
    tk.Button(frame, text="OK", font=FONT, width=12, command=ok).pack(side=tk.LEFT, padx=5)
    tk.Button(frame, text="Выйти", font=FONT, width=12, command=win.destroy).pack(side=tk.LEFT, padx=5)
    win.grab_set()
    root.wait_window(win)
    return result[0] if result else None


def ask_text(root, title, prompt, value=""):
    win = tk.Toplevel(root)
    win.title(title)
    win.resizable(False, False)
    win.transient(root)
    tk.Label(win, text=prompt, font=FONT, justify=tk.LEFT, wraplength=420).pack(padx=20, pady=(15, 5), anchor="w")
    entry = tk.Entry(win, font=FONT, width=45)
    entry.insert(0, value)
    entry.pack(padx=20, pady=5)
    result = []

    def ok():
        result.append(entry.get().strip())
        win.destroy()

    frame = tk.Frame(win)
    frame.pack(pady=12)
    tk.Button(frame, text="OK", font=FONT, width=12, command=ok).pack(side=tk.LEFT, padx=5)
    tk.Button(frame, text="Выйти", font=FONT, width=12, command=win.destroy).pack(side=tk.LEFT, padx=5)
    entry.focus()
    win.bind("<Return>", lambda e: ok())
    win.grab_set()
    root.wait_window(win)
    return result[0] if result else None


def ask_number(root, title, prompt, minimum, maximum):
    while True:
        text = ask_text(root, title, prompt)
        if text is None:
            return None
        if text.isdigit() and minimum <= int(text) <= maximum:
            return int(text)
        messagebox.showerror("Ошибка", "Введите целое число от %d до %d." % (minimum, maximum))


def make_list(parent, caption, width=60, height=12):
    frame = tk.Frame(parent)
    tk.Label(frame, text=caption, font=("Arial", 12, "bold")).pack(anchor="w")
    scroll = tk.Scrollbar(frame)
    scroll.pack(side=tk.RIGHT, fill=tk.Y)
    box = tk.Listbox(frame, width=width, height=height, font=FONT, yscrollcommand=scroll.set, exportselection=False)
    box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scroll.config(command=box.yview)
    return frame, box


def selected(box, items):
    index = box.curselection()
    return items[index[0]] if index else None


def buttons(parent, items, side=tk.LEFT):
    frame = tk.Frame(parent)
    for text, command in items:
        tk.Button(frame, text=text, font=FONT, command=command).pack(side=side, padx=4, pady=3, fill=tk.X)
    return frame
