# panel.py – общая часть окон ролей (базовый класс Panel)
import tkinter as tk

from utils import *
from dialogs import FONT, TITLE


class Panel:

    def __init__(self, app, title):
        self.app = app
        self.root = app.root
        self.users, self.products, self.orders = app.users, app.products, app.orders
        self.user = app.user
        self.root.title(title)
        self.frame = tk.Frame(self.root, padx=15, pady=10)
        self.frame.pack(fill=tk.BOTH, expand=True)
        top = tk.Frame(self.frame)
        top.pack(fill=tk.X)
        tk.Label(top, text=title, font=TITLE).pack(side=tk.LEFT)
        tk.Button(top, text="Выйти", font=FONT, command=self.logout).pack(side=tk.RIGHT, padx=4)
        self.msg_button = tk.Button(top, text="Сообщения", font=FONT, command=self.show_messages)
        self.msg_button.pack(side=tk.RIGHT, padx=4)
        tk.Label(top, text="%s (%s)" % (self.user["fio"], self.user["role"]), font=FONT).pack(side=tk.RIGHT, padx=10)
        self.update_messages()

    def save(self):
        save_all(self.users, self.products, self.orders)
        self.update_messages()

    def log(self, order, action):
        add_history(order, action, self.user)

    def update_messages(self):
        count = len(self.user.get("messages", []))
        self.msg_button.config(text="Сообщения (%d)" % count if count else "Сообщения")

    def show_messages(self):
        win = tk.Toplevel(self.root)
        win.title("Сообщения")
        text = tk.Text(win, font=FONT, width=80, height=20, wrap=tk.WORD)
        text.pack(padx=10, pady=10)
        text.insert(tk.END, "\n".join(reversed(self.user.get("messages", []))) or "Сообщений нет.")
        text.config(state=tk.DISABLED)
        tk.Button(win, text="Выйти", font=FONT, command=win.destroy).pack(pady=5)

    def logout(self):
        self.save()
        self.frame.destroy()
        self.app.show_login()
