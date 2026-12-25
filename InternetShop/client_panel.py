# client_panel.py – окно клиента: каталог, корзина, оформление и оплата заказа
import tkinter as tk
from tkinter import messagebox
from datetime import datetime, timedelta

from utils import *
from dialogs import FONT, form, choose, make_list, selected, buttons
from orders_window import order_details
from panel import Panel


class ClientPanel(Panel):
    def __init__(self, app):
        super().__init__(app, "Окно клиента")
        self.cart = []
        body = tk.Frame(self.frame)
        body.pack(fill=tk.X, pady=10)
        left, self.catalog_box = make_list(body, "Каталог товаров", 60, 16)
        left.grid(row=0, column=0, padx=5, sticky="nsew")
        bottom = tk.Frame(body)
        bottom.grid(row=1, column=0, pady=5)
        tk.Label(bottom, text="Количество:", font=FONT).pack(side=tk.LEFT)
        self.quantity = tk.Entry(bottom, font=FONT, width=5)
        self.quantity.insert(0, "1")
        self.quantity.pack(side=tk.LEFT, padx=5)
        tk.Button(bottom, text="Добавить в корзину", font=FONT, command=self.add_to_cart).pack(side=tk.LEFT, padx=5)
        right, self.cart_box = make_list(body, "Корзина", 45, 16)
        right.grid(row=0, column=1, padx=5, sticky="nsew")
        cart_buttons = tk.Frame(body)
        cart_buttons.grid(row=1, column=1, pady=5)
        self.total = tk.Label(cart_buttons, text="Итого: 0 руб.", font=("Arial", 12, "bold"))
        self.total.pack(side=tk.LEFT, padx=5)
        tk.Button(cart_buttons, text="Удалить из корзины", font=FONT, command=self.remove_from_cart).pack(side=tk.LEFT, padx=5)
        tk.Button(cart_buttons, text="Оформить заказ", font=FONT, command=self.checkout).pack(side=tk.LEFT, padx=5)
        tk.Button(self.frame, text="Мои заказы", font=FONT, command=self.my_orders).pack(pady=5)
        self.update_lists()

    def update_lists(self):
        self.catalog_box.delete(0, tk.END)
        for p in self.products:
            stock = "%d шт." % p["quantity"] if p["quantity"] > 0 else "нет в наличии"
            self.catalog_box.insert(tk.END, "%s - %d руб. - %s" % (p["name"], p["price"], stock))
        self.cart_box.delete(0, tk.END)
        for c in self.cart:
            self.cart_box.insert(tk.END, "%s - %d шт. - %d руб." % (c["name"], c["quantity"], c["price"] * c["quantity"]))
        self.total.config(text="Итого: %d руб." % sum(c["price"] * c["quantity"] for c in self.cart))

    def add_to_cart(self, product=None):
        p = product or selected(self.catalog_box, self.products)
        if not p:
            return messagebox.showerror("Ошибка", "Выберите товар в каталоге.")
        if not self.quantity.get().isdigit() or int(self.quantity.get()) < 1:
            return messagebox.showerror("Ошибка", "Введите количество (целое число больше нуля).")
        q = int(self.quantity.get())
        in_cart = sum(c["quantity"] for c in self.cart if c["product_id"] == p["id"])
        if q + in_cart > p["quantity"]:
            analogs = [x for x in self.products if x["category"] == p["category"] and x is not p and x["quantity"] >= q]
            if not analogs:
                return messagebox.showerror("Товар закончился", "Товара «%s» нет на складе в нужном количестве, "
                                                                "аналогичных товаров тоже нет." % p["name"])
            k = choose(self.root, "Товар закончился", "Товара «%s» нет на складе в нужном количестве.\n" "Выберите аналогичный товар:" % p["name"],["%s - %d руб." % (a["name"], a["price"]) for a in analogs])
            if k is None:
                return
            p = analogs[k]
        for c in self.cart:
            if c["product_id"] == p["id"]:
                c["quantity"] += q
                break
        else:
            self.cart.append({"product_id": p["id"], "name": p["name"], "price": p["price"], "quantity": q})
        self.update_lists()

    def remove_from_cart(self):
        c = selected(self.cart_box, self.cart)
        if not c:
            return messagebox.showerror("Ошибка", "Выберите товар в корзине.")
        self.cart.remove(c)
        self.update_lists()

    def checkout(self):
        if not self.cart:
            return messagebox.showerror("Ошибка", "Корзина пуста.")
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%d.%m.%Y")
        values = ["", self.user["contacts"], tomorrow]
        while True:
            values = form(self.root, "Оформление заказа", [("Адрес доставки", values[0], False), ("Телефон", values[1], False),("Дата доставки (ДД.ММ.ГГГГ)", values[2], False)], "Подтвердить")
            if values is None:
                return
            if not values[0] or not values[1]:
                messagebox.showerror("Ошибка", "Укажите адрес доставки и телефон.")
                continue
            try:
                date = datetime.strptime(values[2], "%d.%m.%Y")
            except ValueError:
                messagebox.showerror("Ошибка", "Дата указана неверно.")
                continue
            if date.date() < datetime.now().date():
                messagebox.showerror("Ошибка", "Дата доставки не может быть в прошлом.")
                continue
            break
        for c in self.cart:
            p = find_product(self.products, c["product_id"])
            if p["quantity"] < c["quantity"]:
                return messagebox.showerror("Ошибка", "Товар «%s» закончился. Удалите его из корзины." % p["name"])
        order = {"id": new_id(self.orders), "date": now(), "client": self.user["login"], "client_fio": self.user["fio"], "address": values[0], "phone": values[1], "delivery_date": values[2], "status": OFORMLEN, "payment": "Не оплачен", "courier": "", "reason": "", "items": [dict(c, status="Ожидает отбора") for c in self.cart]}
        for c in self.cart:
            find_product(self.products, c["product_id"])["quantity"] -= c["quantity"]
        order["cost"] = order_cost(order)
        self.log(order, "Заказ оформлен на сумму %d руб., доставка %s" % (order["cost"], order["delivery_date"]))
        self.orders.append(order)
        self.cart = []
        self.save()
        self.update_lists()
        messagebox.showinfo("Заказ оформлен", "Заказ №%d оформлен. Сумма: %d руб.\nТеперь оплатите заказ." % (order["id"], order["cost"]))
        self.pay(order)

    def pay(self, order):
        values = ["", "", "", ""]
        while True:
            values = form(self.root, "Оплата заказа №%d (%d руб.)" % (order["id"], order["cost"]), [("Номер карты", values[0], False), ("Срок действия (ММ/ГГ)", values[1], False), ("CVV", values[2], True), ("Владелец карты", values[3], False)], "Оплатить")
            if values is None:
                messagebox.showinfo("Оплата", "Заказ ожидает оплаты. Оплатить его можно в окне «Мои заказы».")
                return
            error = check_card(values[0], values[1], values[2]) or ("" if values[3] else "Укажите владельца карты.")
            if not error:
                break
            self.log(order, "Неудачная попытка оплаты: " + error)
            if not messagebox.askretrycancel("Оплата не прошла", error + "\n\nПовторить оплату?"):
                if messagebox.askyesno("Отказ от оплаты", "Отказаться от оплаты и отменить заказ №%d?" % order["id"]):
                    cancel_order(order, self.products, self.users, "оплата не поступила", self.user)
                    self.save()
                    self.update_lists()
                return
        order["payment"] = "Оплачен"
        order["status"] = OPLACHEN
        self.log(order, "Заказ оплачен картой *%s" % values[0].replace(" ", "")[-4:])
        send_message(self.users, "Кладовщик", "Новый оплаченный заказ №%d ожидает сборки." % order["id"])
        self.save()
        messagebox.showinfo("Оплата", "Оплата прошла успешно. Заказ №%d передан на склад." % order["id"])

    def my_orders(self):
        win = tk.Toplevel(self.root)
        win.title("Мои заказы")
        frame, box = make_list(win, "Мои заказы", 90, 12)
        frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        mine = []

        def update():
            mine[:] = [o for o in self.orders if o["client"] == self.user["login"]]
            box.delete(0, tk.END)
            for o in mine:
                box.insert(tk.END, "Заказ №%d от %s - %d руб. - %s - оплата: %s" % (o["id"], o["date"], o["cost"], o["status"], o["payment"]))

        def details():
            o = selected(box, mine)
            if o:
                order_details(win, o, self.users)
            else:
                messagebox.showerror("Ошибка", "Выберите заказ.", parent=win)

        def pay():
            o = selected(box, mine)
            if not o or o["status"] != OFORMLEN:
                return messagebox.showerror("Ошибка", "Выберите неоплаченный заказ.", parent=win)
            self.pay(o)
            update()

        def cancel():
            o = selected(box, mine)
            if not o:
                return messagebox.showerror("Ошибка", "Выберите заказ.", parent=win)
            if o["status"] not in (OFORMLEN, OPLACHEN, SBORKA):
                return messagebox.showerror("Ошибка", "Этот заказ уже нельзя отменить.", parent=win)
            if messagebox.askyesno("Подтверждение", "Отменить заказ №%d?" % o["id"], parent=win):
                cancel_order(o, self.products, self.users, "клиент отказался от заказа", self.user)
                self.save()
                self.update_lists()
                update()

        buttons(win, [("Подробнее", details), ("Оплатить заказ", pay), ("Отменить заказ", cancel), ("Выйти", win.destroy)]).pack(pady=5)
        update()
