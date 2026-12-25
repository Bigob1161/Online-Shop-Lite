# orders_window.py – окно «Все заказы» и карточка заказа с историей
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from datetime import datetime

from utils import *
from dialogs import FONT, buttons


def order_details(root, o, users=None):
    win = tk.Toplevel(root)
    win.title("Заказ №%d" % o["id"])
    courier = find_user(users, o.get("courier", "")) if users else None
    lines = ["Заказ №%d от %s" % (o["id"], o["date"]),
             "Клиент: %s, тел. %s" % (o["client_fio"], o["phone"]),
             "Адрес доставки: %s" % o["address"],
             "Дата доставки: %s" % o["delivery_date"],
             "Статус: %s" % o["status"],
             "Оплата: %s, сумма %d руб." % (o["payment"], o["cost"]),
             "Курьер: %s" % (courier["fio"] if courier else (o.get("courier") or "не назначен"))]
    if o.get("reason"):
        lines.append("Причина невручения: %s" % o["reason"])
    lines += ["", "Состав заказа:"]
    lines += ["  %s - %d шт. x %d руб. - %s" % (i["name"], i["quantity"], i["price"], i["status"]) for i in o["items"]]
    lines += ["", "История заказа:"]
    lines += ["  %s  %s  [%s]" % (h["time"], h["action"], h["user"]) for h in o.get("history", [])] or ["  записей нет"]
    text = tk.Text(win, font=FONT, width=95, height=min(32, len(lines) + 2), wrap=tk.WORD)
    text.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
    text.insert(tk.END, "\n".join(lines))
    text.config(state=tk.DISABLED)
    tk.Button(win, text="Выйти", font=FONT, width=12, command=win.destroy).pack(pady=(0, 10))


class AllOrdersWindow:
    COLUMNS = [("id", "№", 40), ("date", "Оформлен", 125), ("client", "Клиент", 150), ("delivery", "Дата доставки", 115),
               ("cost", "Сумма, руб.", 95), ("payment", "Оплата", 85), ("status", "Статус", 140),
               ("courier", "Курьер", 135), ("last", "Последнее действие", 420)]

    def __init__(self, root, orders, users):
        self.orders, self.users = orders, users
        self.win = tk.Toplevel(root)
        self.win.title("Все заказы")
        top = tk.Frame(self.win)
        top.pack(fill=tk.X, padx=10, pady=(10, 5))
        tk.Label(top, text="Статус:", font=FONT).pack(side=tk.LEFT)
        self.status = ttk.Combobox(top, font=FONT, width=20, state="readonly",
                                   values=["Все"] + [OFORMLEN, OPLACHEN, SBORKA, SOBRAN, PEREDAN, V_PUTI, DOSTAVLEN, NE_DOSTAVLEN, OTMENEN])
        self.status.set("Все")
        self.status.pack(side=tk.LEFT, padx=5)
        self.status.bind("<<ComboboxSelected>>", lambda e: self.update())
        tk.Label(top, text="Дата доставки (ДД.ММ.ГГГГ):", font=FONT).pack(side=tk.LEFT, padx=(15, 0))
        self.date = tk.Entry(top, font=FONT, width=12)
        self.date.pack(side=tk.LEFT, padx=5)
        self.date.bind("<Return>", lambda e: self.update())
        buttons(top, [("Показать", self.update), ("Сегодня", self.today), ("Все даты", self.all_dates)]).pack(side=tk.LEFT)
        frame = tk.Frame(self.win)
        frame.pack(fill=tk.BOTH, expand=True, padx=10)
        self.table = ttk.Treeview(frame, columns=[c[0] for c in self.COLUMNS], show="headings", height=12)
        for key, caption, width in self.COLUMNS:
            self.table.heading(key, text=caption)
            self.table.column(key, width=width, anchor="w")
        scroll = tk.Scrollbar(frame, command=self.table.yview)
        self.table.config(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.table.bind("<Double-1>", lambda e: self.details())
        self.summary = tk.Label(self.win, font=FONT, justify=tk.LEFT)
        self.summary.pack(anchor="w", padx=10, pady=5)
        buttons(self.win, [("Подробнее и история", self.details), ("Обновить", self.update), ("Выйти", self.win.destroy)]).pack(pady=(0, 10))
        self.shown = []
        self.update()

    def today(self):
        self.date.delete(0, tk.END)
        self.date.insert(0, datetime.now().strftime("%d.%m.%Y"))
        self.update()

    def all_dates(self):
        self.date.delete(0, tk.END)
        self.update()

    def update(self):
        status, date = self.status.get(), self.date.get().strip()
        self.shown = [o for o in self.orders if (status == "Все" or o["status"] == status) and (not date or o["delivery_date"] == date)]
        self.table.delete(*self.table.get_children())
        for o in self.shown:
            courier = find_user(self.users, o.get("courier", ""))
            status_text = o["status"] + (" (нехватка)" if any(i["status"] == "Нехватка" for i in o["items"]) else "")
            self.table.insert("", tk.END, values=(o["id"], o["date"], o["client_fio"], o["delivery_date"], o["cost"], o["payment"],
                                                  status_text, courier["fio"] if courier else "-", last_action(o)))
        count = {}
        for o in self.shown:
            count[o["status"]] = count.get(o["status"], 0) + 1
        self.summary.config(text="Показано заказов: %d.  %s" % (len(self.shown), ",  ".join("%s: %d" % (k, v) for k, v in count.items())))

    def details(self):
        sel = self.table.selection()
        if not sel:
            return messagebox.showerror("Ошибка", "Выберите заказ в таблице.", parent=self.win)
        order_details(self.win, self.shown[self.table.index(sel[0])], self.users)
