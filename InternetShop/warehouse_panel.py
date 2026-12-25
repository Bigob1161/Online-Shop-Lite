# warehouse_panel.py – окно кладовщика: подбор товаров по заказу
import tkinter as tk
from tkinter import messagebox

from utils import *
from dialogs import FONT, ask_text, ask_number, make_list, selected, buttons
from panel import Panel


class WarehousePanel(Panel):
    def __init__(self, app):
        super().__init__(app, "Окно кладовщика")
        self.current = None
        body = tk.Frame(self.frame)
        body.pack(fill=tk.X, pady=10)
        left, self.order_box = make_list(body, "Заказы на сборку", 40, 16)
        left.grid(row=0, column=0, padx=5, sticky="nsew")
        tk.Button(body, text="Открыть заказ", font=FONT, command=self.open_order).grid(row=1, column=0, pady=5)
        right, self.item_box = make_list(body, "Товары заказа", 60, 16)
        right.grid(row=0, column=1, padx=5, sticky="nsew")
        buttons(body, [("Отметить отобранным", self.pick), ("Товара не хватает", self.shortage)]).grid(row=1, column=1, pady=(5, 0))
        buttons(body, [("Связаться с диспетчером", self.contact), ("Заказ собран", self.done)]).grid(row=2, column=1)
        self.update_lists()

    def waiting(self):
        return [o for o in self.orders if o["status"] in (OPLACHEN, SBORKA)]

    def update_lists(self):
        self.order_box.delete(0, tk.END)
        for o in self.waiting():
            self.order_box.insert(tk.END, "Заказ №%d - %s - %s" % (o["id"], o["delivery_date"], o["status"]))
        self.item_box.delete(0, tk.END)
        if self.current:
            for i in self.current["items"]:
                self.item_box.insert(tk.END, "%s - %d шт. - %s" % (i["name"], i["quantity"], i["status"]))

    def open_order(self):
        o = selected(self.order_box, self.waiting())
        if not o:
            return messagebox.showerror("Ошибка", "Выберите заказ.")
        self.current = o
        if o["status"] != SBORKA:
            o["status"] = SBORKA
            self.log(o, "Начата сборка заказа на складе")
        self.save()
        self.update_lists()

    def selected_item(self):
        if not self.current:
            messagebox.showerror("Ошибка", "Сначала откройте заказ.")
            return None
        item = selected(self.item_box, self.current["items"])
        if not item:
            messagebox.showerror("Ошибка", "Выберите товар заказа.")
        elif item["status"] != "Ожидает отбора":
            messagebox.showerror("Ошибка", "Эта позиция уже обработана.")
            item = None
        return item

    def pick(self):
        item = self.selected_item()
        if item:
            item["status"] = "Отобрана"
            self.log(self.current, "Товар «%s» (%d шт.) отобран со склада" % (item["name"], item["quantity"]))
            self.save()
            self.update_lists()

    def shortage(self):
        item = self.selected_item()
        if not item:
            return
        n = ask_number(self.root, "Товара не хватает", "Сколько штук товара «%s» есть на складе?\n(в заказе %d шт.)" % (item["name"], item["quantity"]), 0, item["quantity"] - 1)
        if n is None:
            return
        item["status"] = "Нехватка"
        item["available"] = n
        self.log(self.current, "Не хватает товара «%s»: есть %d из %d шт., обращение к диспетчеру" % (item["name"], n, item["quantity"]))
        send_message(self.users, "Диспетчер", "Кладовщик: в заказе №%d не хватает товара «%s» (есть %d из %d шт.). Нужно решение." % (self.current["id"], item["name"], n, item["quantity"]))
        self.save()
        self.update_lists()
        messagebox.showinfo("Обращение отправлено", "Диспетчер получил сообщение и примет решение по этой позиции.")

    def contact(self):
        text = ask_text(self.root, "Связаться с диспетчером", "Текст сообщения:")
        if text:
            send_message(self.users, "Диспетчер", "Кладовщик %s: %s" % (self.user["fio"], text))
            self.save()
            messagebox.showinfo("Готово", "Сообщение отправлено диспетчеру.")

    def done(self):
        if not self.current:
            return messagebox.showerror("Ошибка", "Сначала откройте заказ.")
        if any(i["status"] in ("Ожидает отбора", "Нехватка") for i in self.current["items"]):
            return messagebox.showerror("Ошибка", "Не все позиции обработаны.")
        self.current["status"] = SOBRAN
        self.log(self.current, "Заказ собран и ожидает курьера")
        send_message(self.users, "Диспетчер", "Заказ №%d собран и ожидает курьера." % self.current["id"])
        messagebox.showinfo("Готово", "Заказ №%d собран." % self.current["id"])
        self.current = None
        self.save()
        self.update_lists()
