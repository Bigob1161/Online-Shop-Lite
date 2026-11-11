# gui.py - окна программы (граничные классы диаграммы классов)
import tkinter as tk
from datetime import datetime, timedelta
from tkinter import messagebox, simpledialog

from utils import *

FONT = ("Arial", 11)
TITLE = ("Arial", 15, "bold")


# ---------- вспомогательные функции интерфейса ----------
def form(root, title, fields, button="OK"):
    """Окно с полями ввода. fields - список (подпись, значение по умолчанию, скрыть ввод).
    Возвращает список введённых значений или None, если окно закрыли."""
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
    """Окно выбора одного варианта из списка. Возвращает номер варианта или None."""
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


class Panel:
    """Общая часть всех окон: заголовок, кнопки «Сообщения» и «Выйти»."""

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


# ======================================================================
# Вход в систему и регистрация
# ======================================================================
class LoginWindow:
    def __init__(self, app):
        self.app = app
        app.root.title("Вход в систему")
        self.frame = tk.Frame(app.root, padx=40, pady=30)
        self.frame.pack()
        tk.Label(self.frame, text="Интернет-магазин", font=("Arial", 18, "bold")).grid(row=0, column=0, columnspan=2)
        tk.Label(self.frame, text="Авторизация", font=FONT).grid(row=1, column=0, columnspan=2, pady=(0, 15))
        tk.Label(self.frame, text="Логин:", font=FONT).grid(row=2, column=0, sticky="e", pady=4)
        self.login = tk.Entry(self.frame, font=FONT, width=25)
        self.login.grid(row=2, column=1, pady=4)
        tk.Label(self.frame, text="Пароль:", font=FONT).grid(row=3, column=0, sticky="e", pady=4)
        self.password = tk.Entry(self.frame, font=FONT, width=25, show="*")
        self.password.grid(row=3, column=1, pady=4)
        tk.Button(self.frame, text="Войти", font=FONT, width=20, command=self.enter).grid(row=4, column=0, columnspan=2, pady=(15, 4))
        tk.Button(self.frame, text="Регистрация", font=FONT, width=20, command=self.register).grid(row=5, column=0, columnspan=2, pady=4)
        tk.Button(self.frame, text="Выход", font=FONT, width=20, command=app.exit).grid(row=6, column=0, columnspan=2, pady=4)
        self.login.focus()
        app.root.bind("<Return>", lambda e: self.enter())

    def enter(self):
        # Проверить логин и пароль()
        user = find_user(self.app.users, self.login.get().strip())
        if not user or user["password"] != self.password.get():
            messagebox.showerror("Ошибка", "Неверный логин или пароль. Повторите ввод.")
            self.password.delete(0, tk.END)
            return
        self.app.root.unbind("<Return>")
        self.frame.destroy()
        self.app.open_panel(user)   # Открыть подсистему по роли()

    def register(self):
        values = ["", "", "", ""]
        while True:
            values = form(self.app.root, "Регистрация", [("ФИО", values[0], False), ("Телефон", values[1], False),
                                                         ("Логин", values[2], False), ("Пароль", values[3], True)],
                          "Зарегистрироваться")
            if values is None:   # выход из формы
                return
            fio, phone, login, password = values
            if not all(values):
                messagebox.showerror("Ошибка", "Не все поля заполнены.")
            elif find_user(self.app.users, login):   # Проверить уникальность логина()
                messagebox.showerror("Ошибка", "Пользователь с таким логином уже существует.")
            elif len(password) < 4:
                messagebox.showerror("Ошибка", "Пароль должен быть не короче 4 символов.")
            else:
                break
        user = {"login": login, "password": password, "fio": fio, "role": "Клиент", "contacts": phone, "messages": []}
        self.app.users.append(user)
        save_users(self.app.users)
        messagebox.showinfo("Регистрация", "Регистрация прошла успешно.")
        self.app.root.unbind("<Return>")
        self.frame.destroy()
        self.app.open_panel(user)


# ======================================================================
# Окно администратора
# ======================================================================
class AdminPanel(Panel):
    def __init__(self, app):
        super().__init__(app, "Окно администратора")
        body = tk.Frame(self.frame)
        body.pack(fill=tk.X, pady=10)
        left, self.product_box = make_list(body, "Список товаров", 55)
        left.grid(row=0, column=0, padx=5, sticky="nsew")
        buttons(body, [("Добавить товар", self.add_product), ("Изменить товар", self.edit_product),
                       ("Удалить товар", self.delete_product)]).grid(row=1, column=0)
        right, self.user_box = make_list(body, "Список сотрудников", 55)
        right.grid(row=0, column=1, padx=5, sticky="nsew")
        buttons(body, [("Добавить сотрудника", self.add_employee), ("Изменить сотрудника", self.edit_employee),
                       ("Удалить сотрудника", self.delete_employee)]).grid(row=1, column=1)
        tk.Button(self.frame, text="Сохранить данные", font=FONT, command=self.save_data).pack(pady=5)
        self.update_lists()

    def employees(self):
        return [u for u in self.users if u["role"] != "Клиент"]

    def update_lists(self):
        self.product_box.delete(0, tk.END)
        for p in self.products:
            self.product_box.insert(tk.END, "%s - %s - %d руб. - %d шт." % (p["name"], p["category"], p["price"], p["quantity"]))
        self.user_box.delete(0, tk.END)
        for u in self.employees():
            self.user_box.insert(tk.END, "%s - %s - логин: %s" % (u["fio"], u["role"], u["login"]))

    def product_form(self, title, p):
        values = [p["name"], p["category"], str(p["price"]), str(p["quantity"])]
        while True:
            values = form(self.root, title, [("Название", values[0], False), ("Категория", values[1], False),
                                             ("Цена, руб.", values[2], False), ("Количество", values[3], False)])
            if values is None:
                return None
            # Проверить данные товара()
            if not all(values):
                messagebox.showerror("Ошибка", "Не все поля заполнены.")
            elif not values[2].isdigit() or not values[3].isdigit() or int(values[2]) <= 0:
                messagebox.showerror("Ошибка", "Цена и количество должны быть целыми числами, цена больше нуля.")
            elif any(x["name"].lower() == values[0].lower() and x is not p for x in self.products):
                messagebox.showerror("Ошибка", "Такой товар уже есть в каталоге.")
            else:
                return values

    def add_product(self):
        values = self.product_form("Добавление товара", {"name": "", "category": "", "price": "", "quantity": ""})
        if values:
            self.products.append({"id": new_id(self.products), "name": values[0], "category": values[1],
                                  "price": int(values[2]), "quantity": int(values[3])})
            self.save()
            self.update_lists()
            messagebox.showinfo("Готово", "Товар добавлен в каталог.")

    def edit_product(self):
        p = selected(self.product_box, self.products)
        if not p:
            return messagebox.showerror("Ошибка", "Выберите товар.")
        values = self.product_form("Изменение товара", p)
        if values:
            p.update(name=values[0], category=values[1], price=int(values[2]), quantity=int(values[3]))
            self.save()
            self.update_lists()
            messagebox.showinfo("Готово", "Данные товара изменены.")

    def delete_product(self):
        p = selected(self.product_box, self.products)
        if not p:
            return messagebox.showerror("Ошибка", "Выберите товар.")
        # Проверить незавершённые заказы()
        for o in self.orders:
            if o["status"] not in (DOSTAVLEN, OTMENEN) and any(i["product_id"] == p["id"] for i in o["items"]):
                return messagebox.showerror("Ошибка", "Товар нельзя удалить: он есть в незавершённом заказе №%d." % o["id"])
        if messagebox.askyesno("Подтверждение", "Удалить товар «%s»?" % p["name"]):
            self.products.remove(p)
            self.save()
            self.update_lists()

    def add_employee(self):
        values = ["", "", "", "Курьер"]
        while True:
            values = form(self.root, "Добавление сотрудника", [("ФИО", values[0], False), ("Телефон", values[1], False),
                                                              ("Логин", values[2], False),
                                                              ("Должность (Администратор, Кладовщик, Диспетчер, Курьер)", values[3], False)])
            if values is None:
                return
            if not all(values):
                messagebox.showerror("Ошибка", "Не все поля заполнены.")
            elif values[3] not in ("Администратор", "Кладовщик", "Диспетчер", "Курьер"):
                messagebox.showerror("Ошибка", "Должность указана неверно.")
            elif find_user(self.users, values[2]):
                messagebox.showerror("Ошибка", "Сотрудник с таким логином уже существует.")
            else:
                break
        password = str(datetime.now().microsecond % 9000 + 1000) + values[2][:2]   # Сформировать пароль()
        user = {"login": values[2], "password": password, "fio": values[0], "role": values[3], "contacts": values[1], "messages": []}
        if values[3] == "Курьер":
            user.update(status="Свободен", location="")
        self.users.append(user)
        self.save()
        self.update_lists()
        messagebox.showinfo("Сотрудник добавлен", "Логин: %s\nПароль: %s\n\nПередайте эти данные сотруднику." % (values[2], password))

    def edit_employee(self):
        u = selected(self.user_box, self.employees())
        if not u:
            return messagebox.showerror("Ошибка", "Выберите сотрудника.")
        values = form(self.root, "Изменение сотрудника", [("ФИО", u["fio"], False), ("Телефон", u["contacts"], False),
                                                          ("Должность", u["role"], False), ("Пароль", u["password"], False)])
        if values:
            if not all(values) or values[2] not in ("Администратор", "Кладовщик", "Диспетчер", "Курьер"):
                return messagebox.showerror("Ошибка", "Данные введены неверно.")
            u.update(fio=values[0], contacts=values[1], role=values[2], password=values[3])
            if u["role"] == "Курьер":
                u.setdefault("status", "Свободен")
                u.setdefault("location", "")
            self.save()
            self.update_lists()
            messagebox.showinfo("Готово", "Данные сотрудника изменены.")

    def delete_employee(self):
        u = selected(self.user_box, self.employees())
        if not u:
            return messagebox.showerror("Ошибка", "Выберите сотрудника.")
        if u is self.user:
            return messagebox.showerror("Ошибка", "Нельзя удалить самого себя.")
        for o in self.orders:
            if o.get("courier") == u["login"] and o["status"] in (PEREDAN, V_PUTI):
                return messagebox.showerror("Ошибка", "У курьера есть незавершённый заказ №%d." % o["id"])
        if messagebox.askyesno("Подтверждение", "Удалить сотрудника %s?" % u["fio"]):
            self.users.remove(u)
            self.save()
            self.update_lists()

    def save_data(self):
        self.save()
        messagebox.showinfo("Сохранение", "Данные сохранены в файлы.")


# ======================================================================
# Окно клиента: каталог, корзина, оформление и оплата заказа
# ======================================================================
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
        # Рассчитать стоимость()
        self.total.config(text="Итого: %d руб." % sum(c["price"] * c["quantity"] for c in self.cart))

    def add_to_cart(self, product=None):
        p = product or selected(self.catalog_box, self.products)
        if not p:
            return messagebox.showerror("Ошибка", "Выберите товар в каталоге.")
        if not self.quantity.get().isdigit() or int(self.quantity.get()) < 1:
            return messagebox.showerror("Ошибка", "Введите количество (целое число больше нуля).")
        q = int(self.quantity.get())
        in_cart = sum(c["quantity"] for c in self.cart if c["product_id"] == p["id"])
        # Проверить наличие товара()
        if q + in_cart > p["quantity"]:
            analogs = [x for x in self.products if x["category"] == p["category"] and x is not p and x["quantity"] >= q]
            if not analogs:
                return messagebox.showerror("Товар закончился", "Товара «%s» нет на складе в нужном количестве, "
                                                                "аналогичных товаров тоже нет." % p["name"])
            k = choose(self.root, "Товар закончился", "Товара «%s» нет на складе в нужном количестве.\n"
                       "Выберите аналогичный товар:" % p["name"],
                       ["%s - %d руб." % (a["name"], a["price"]) for a in analogs])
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
            values = form(self.root, "Оформление заказа", [("Адрес доставки", values[0], False), ("Телефон", values[1], False),
                                                          ("Дата доставки (ДД.ММ.ГГГГ)", values[2], False)], "Подтвердить")
            if values is None:
                return
            # Проверить адрес доставки()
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
        # Создать заказ() - товары резервируются на складе
        for c in self.cart:
            p = find_product(self.products, c["product_id"])
            if p["quantity"] < c["quantity"]:
                return messagebox.showerror("Ошибка", "Товар «%s» закончился. Удалите его из корзины." % p["name"])
        order = {"id": new_id(self.orders), "date": now(), "client": self.user["login"], "client_fio": self.user["fio"],
                 "address": values[0], "phone": values[1], "delivery_date": values[2], "status": OFORMLEN,
                 "payment": "Не оплачен", "courier": "", "reason": "",
                 "items": [dict(c, status="Ожидает отбора") for c in self.cart]}
        for c in self.cart:
            find_product(self.products, c["product_id"])["quantity"] -= c["quantity"]
        order["cost"] = order_cost(order)
        self.orders.append(order)
        self.cart = []
        self.save()
        self.update_lists()
        messagebox.showinfo("Заказ оформлен", "Заказ №%d оформлен. Сумма: %d руб.\nТеперь оплатите заказ." % (order["id"], order["cost"]))
        self.pay(order)

    def pay(self, order):
        values = ["", "", "", ""]
        while True:
            values = form(self.root, "Оплата заказа №%d (%d руб.)" % (order["id"], order["cost"]),
                          [("Номер карты", values[0], False), ("Срок действия (ММ/ГГ)", values[1], False),
                           ("CVV", values[2], True), ("Владелец карты", values[3], False)], "Оплатить")
            if values is None:
                messagebox.showinfo("Оплата", "Заказ ожидает оплаты. Оплатить его можно в окне «Мои заказы».")
                return
            error = check_card(values[0], values[1], values[2]) or ("" if values[3] else "Укажите владельца карты.")
            if not error:
                break
            # Альтернативный поток: оплата не прошла
            if not messagebox.askretrycancel("Оплата не прошла", error + "\n\nПовторить оплату?"):
                if messagebox.askyesno("Отказ от оплаты", "Отказаться от оплаты и отменить заказ №%d?" % order["id"]):
                    cancel_order(order, self.products, self.users, "оплата не поступила")
                    self.save()
                    self.update_lists()
                return
        # Оплатить заказ()
        order["payment"] = "Оплачен"
        order["status"] = OPLACHEN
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
                items = "\n".join("  %s - %d шт. - %s" % (i["name"], i["quantity"], i["status"]) for i in o["items"])
                messagebox.showinfo("Заказ №%d" % o["id"], "Статус: %s\nОплата: %s\nАдрес: %s\nДата доставки: %s\n\nТовары:\n%s"
                                    % (o["status"], o["payment"], o["address"], o["delivery_date"], items), parent=win)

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
                cancel_order(o, self.products, self.users, "клиент отказался от заказа")
                self.save()
                self.update_lists()
                update()

        buttons(win, [("Подробнее", details), ("Оплатить заказ", pay), ("Отменить заказ", cancel), ("Выйти", win.destroy)]).pack(pady=5)
        update()


# ======================================================================
# Окно кладовщика: подбор товаров по заказу
# ======================================================================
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
        o["status"] = SBORKA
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
        if item:   # Проверить наличие на складе() - товара достаточно
            item["status"] = "Отобрана"
            self.save()
            self.update_lists()

    def shortage(self):
        item = self.selected_item()
        if not item:
            return
        n = simpledialog.askinteger("Товара не хватает", "Сколько штук товара «%s» есть на складе?\n(в заказе %d шт.)"
                                    % (item["name"], item["quantity"]), minvalue=0, maxvalue=item["quantity"] - 1, parent=self.root)
        if n is None:
            return
        # Отправить обращение диспетчеру()
        item["status"] = "Нехватка"
        item["available"] = n
        send_message(self.users, "Диспетчер", "Кладовщик: в заказе №%d не хватает товара «%s» (есть %d из %d шт.). Нужно решение."
                     % (self.current["id"], item["name"], n, item["quantity"]))
        self.save()
        self.update_lists()
        messagebox.showinfo("Обращение отправлено", "Диспетчер получил сообщение и примет решение по этой позиции.")

    def contact(self):
        text = simpledialog.askstring("Связаться с диспетчером", "Текст сообщения:", parent=self.root)
        if text:
            send_message(self.users, "Диспетчер", "Кладовщик %s: %s" % (self.user["fio"], text))
            self.save()
            messagebox.showinfo("Готово", "Сообщение отправлено диспетчеру.")

    def done(self):
        if not self.current:
            return messagebox.showerror("Ошибка", "Сначала откройте заказ.")
        # Проверить все позиции()
        if any(i["status"] in ("Ожидает отбора", "Нехватка") for i in self.current["items"]):
            return messagebox.showerror("Ошибка", "Не все позиции обработаны.")
        self.current["status"] = SOBRAN
        send_message(self.users, "Диспетчер", "Заказ №%d собран и ожидает курьера." % self.current["id"])
        messagebox.showinfo("Готово", "Заказ №%d собран." % self.current["id"])
        self.current = None
        self.save()
        self.update_lists()


# ======================================================================
# Окно диспетчера: распределение заказов и слежение за доставкой
# ======================================================================
class DispatcherPanel(Panel):
    def __init__(self, app):
        super().__init__(app, "Окно диспетчера")
        body = tk.Frame(self.frame)
        body.pack(fill=tk.X, pady=10)
        left, self.order_box = make_list(body, "Заказы", 62, 16)
        left.grid(row=0, column=0, padx=5, sticky="nsew")
        right, self.courier_box = make_list(body, "Курьеры", 45, 16)
        right.grid(row=0, column=1, padx=5, sticky="nsew")
        buttons(self.frame, [("Назначить курьера", self.assign), ("Слежение за доставкой", self.track),
                             ("Связаться с клиентом", self.contact_client), ("Связаться с курьером", self.contact_courier)]).pack()
        buttons(self.frame, [("Решение по нехватке товара", self.decide), ("Повторить доставку", self.redeliver),
                             ("Отменить заказ", self.cancel), ("Обновить", self.update_lists)]).pack()
        self.update_lists()

    def active(self):
        return [o for o in self.orders if o["status"] not in (DOSTAVLEN, OTMENEN)]

    def couriers(self):
        return [u for u in self.users if u["role"] == "Курьер"]

    def update_lists(self):
        self.order_box.delete(0, tk.END)
        for o in self.active():
            mark = " - НЕХВАТКА ТОВАРА" if any(i["status"] == "Нехватка" for i in o["items"]) else ""
            self.order_box.insert(tk.END, "Заказ №%d - %s - курьер: %s%s" % (o["id"], o["status"], o["courier"] or "не назначен", mark))
        self.courier_box.delete(0, tk.END)
        for c in self.couriers():
            self.courier_box.insert(tk.END, "%s - %s" % (c["fio"], c.get("status", "Свободен")))

    def order(self):
        o = selected(self.order_box, self.active())
        if not o:
            messagebox.showerror("Ошибка", "Выберите заказ.")
        return o

    def assign(self, o=None):
        o = o or self.order()
        if not o:
            return
        if o["status"] not in (SOBRAN, NE_DOSTAVLEN):
            return messagebox.showerror("Ошибка", "Курьера можно назначить только собранному заказу.")
        # Найти свободных курьеров()
        if not any(c.get("status") == "Свободен" for c in self.couriers()):
            return messagebox.showwarning("Нет свободных курьеров", "Свободных курьеров нет. Заказ остаётся в очереди.")
        c = selected(self.courier_box, self.couriers())
        if not c:
            return messagebox.showerror("Ошибка", "Выберите курьера.")
        # Проверить доступность курьера()
        if c.get("status") != "Свободен":
            return messagebox.showerror("Курьер занят", "Курьер %s занят. Выберите другого курьера." % c["fio"])
        o["courier"] = c["login"]
        o["status"] = PEREDAN
        c["status"] = "Занят"
        send_message(self.users, c["login"], "Вам назначен заказ №%d. Адрес: %s." % (o["id"], o["address"]))
        send_message(self.users, o["client"], "Заказ №%d передан курьеру %s." % (o["id"], c["fio"]))
        self.save()
        self.update_lists()
        messagebox.showinfo("Готово", "Курьер %s назначен на заказ №%d." % (c["fio"], o["id"]))

    def track(self):
        o = self.order()
        if not o:
            return
        c = find_user(self.users, o["courier"])
        if not c:
            return messagebox.showinfo("Статус заказа", "Заказ №%d: %s. Курьер не назначен." % (o["id"], o["status"]))
        if not c.get("location"):
            # Альтернативный поток: связь с курьером потеряна
            if messagebox.askyesno("Нет данных", "Заказ №%d: %s.\nНет данных о местоположении курьера %s.\n\n"
                                   "Назначить заказ другому курьеру?\n(«Нет» - связаться с курьером)" % (o["id"], o["status"], c["fio"])):
                return self.reassign(o)
            return self.contact_courier(o)
        messagebox.showinfo("Статус заказа", "Заказ №%d: %s\nКурьер: %s, тел. %s\nМестоположение: %s"
                            % (o["id"], o["status"], c["fio"], c["contacts"], c["location"]))

    def reassign(self, o):
        if o["status"] not in (PEREDAN, V_PUTI):
            return messagebox.showerror("Ошибка", "Заказ не находится в доставке.")
        old = find_user(self.users, o["courier"])
        o["status"] = SOBRAN
        old["status"] = "Свободен"
        self.update_lists()
        messagebox.showinfo("Переназначение", "Выберите другого свободного курьера в списке и нажмите «Назначить курьера».")
        send_message(self.users, old["login"], "Заказ №%d передан другому курьеру." % o["id"])
        o["courier"] = ""
        self.save()
        self.update_lists()

    def contact_client(self):
        o = self.order()
        if o:
            text = simpledialog.askstring("Связаться с клиентом", "Сообщение клиенту (заказ №%d, тел. %s):" % (o["id"], o["phone"]), parent=self.root)
            if text:
                send_message(self.users, o["client"], "Диспетчер по заказу №%d: %s" % (o["id"], text))
                self.save()

    def contact_courier(self, o=None):
        c = selected(self.courier_box, self.couriers())
        if o:
            c = find_user(self.users, o["courier"])
        if not c:
            return messagebox.showerror("Ошибка", "Выберите курьера.")
        text = simpledialog.askstring("Связаться с курьером", "Сообщение курьеру %s (тел. %s):" % (c["fio"], c["contacts"]), parent=self.root)
        if text:
            send_message(self.users, c["login"], "Диспетчер: " + text)
            self.save()

    def decide(self):
        o = self.order()
        if not o:
            return
        items = [i for i in o["items"] if i["status"] == "Нехватка"]
        if not items:
            return messagebox.showinfo("Нехватка товара", "В этом заказе нет обращений кладовщика.")
        item = items[0]
        k = choose(self.root, "Решение по заказу №%d" % o["id"], "Не хватает товара «%s»: на складе %d из %d шт.\nВыберите решение:"
                   % (item["name"], item["available"], item["quantity"]),
                   ["Заменить аналогичным товаром", "Уменьшить количество до %d шт." % item["available"], "Исключить позицию из заказа"])
        if k is None:
            return
        product = find_product(self.products, item["product_id"])
        old_cost = o["cost"]
        if k == 0:
            analogs = [p for p in self.products if p["id"] != item["product_id"] and p["quantity"] >= item["quantity"]
                       and (not product or p["category"] == product["category"])]
            if not analogs:
                return messagebox.showerror("Ошибка", "Аналогичных товаров на складе нет. Выберите другое решение.")
            n = choose(self.root, "Замена товара", "Выберите товар для замены:", ["%s - %d руб." % (a["name"], a["price"]) for a in analogs])
            if n is None:
                return
            new = analogs[n]
            new["quantity"] -= item["quantity"]
            o["items"].append({"product_id": new["id"], "name": new["name"], "price": min(new["price"], item["price"]),
                               "quantity": item["quantity"], "status": "Ожидает отбора"})
            item["status"] = "Исключена"
            text = "товар «%s» заменён на «%s»" % (item["name"], new["name"])
        elif k == 1 and item["available"] > 0:
            item["quantity"] = item["available"]
            item["status"] = "Ожидает отбора"
            text = "количество товара «%s» уменьшено до %d шт." % (item["name"], item["available"])
        else:
            item["status"] = "Исключена"
            text = "позиция «%s» исключена из заказа" % item["name"]
        if product:
            product["quantity"] = item["available"] if item["status"] == "Исключена" else 0   # фактический остаток
        o["cost"] = order_cost(o)
        if o["payment"] == "Оплачен" and o["cost"] < old_cost:
            text += ", разница %d руб. возвращена клиенту" % (old_cost - o["cost"])
        send_message(self.users, "Кладовщик", "Решение по заказу №%d: %s." % (o["id"], text))
        send_message(self.users, o["client"], "Состав заказа №%d изменён: %s." % (o["id"], text))
        self.save()
        self.update_lists()
        messagebox.showinfo("Готово", "Решение принято: %s." % text)

    def redeliver(self):
        o = self.order()
        if not o:
            return
        if o["status"] != NE_DOSTAVLEN:
            return messagebox.showerror("Ошибка", "Повторная доставка возможна только для заказа со статусом «Не доставлен».")
        date = simpledialog.askstring("Повторная доставка", "Причина невручения: %s\nНовая дата доставки (ДД.ММ.ГГГГ):" % o["reason"], parent=self.root)
        if not date:
            return
        try:
            datetime.strptime(date, "%d.%m.%Y")
        except ValueError:
            return messagebox.showerror("Ошибка", "Дата указана неверно.")
        o["delivery_date"] = date
        self.assign(o)

    def cancel(self):
        o = self.order()
        if not o:
            return
        if o["status"] in (PEREDAN, V_PUTI):
            return messagebox.showerror("Ошибка", "Заказ находится у курьера.")
        if messagebox.askyesno("Отмена заказа", "Отменить заказ №%d? Товары вернутся на склад, оплата - клиенту." % o["id"]):
            cancel_order(o, self.products, self.users, "отменён диспетчером")
            self.save()
            self.update_lists()


# ======================================================================
# Окно курьера: доставка заказов
# ======================================================================
class CourierPanel(Panel):
    def __init__(self, app):
        super().__init__(app, "Окно курьера")
        self.status = tk.Label(self.frame, font=FONT)
        self.status.pack(anchor="w", pady=5)
        loc = tk.Frame(self.frame)
        loc.pack(anchor="w")
        tk.Label(loc, text="Местоположение:", font=FONT).pack(side=tk.LEFT)
        self.location = tk.Entry(loc, font=FONT, width=40)
        self.location.insert(0, self.user.get("location", ""))
        self.location.pack(side=tk.LEFT, padx=5)
        tk.Button(loc, text="Обновить местоположение", font=FONT, command=self.set_location).pack(side=tk.LEFT)
        body = tk.Frame(self.frame)
        body.pack(fill=tk.X, pady=10)
        left, self.order_box = make_list(body, "Мои заказы", 45, 14)
        left.grid(row=0, column=0, padx=5, sticky="nsew")
        self.order_box.bind("<<ListboxSelect>>", lambda e: self.show_details())
        tk.Label(body, text="Адрес доставки и данные получателя", font=("Arial", 12, "bold")).grid(row=0, column=1, sticky="nw", padx=10)
        self.details = tk.Label(body, font=FONT, justify=tk.LEFT, anchor="nw", width=50, height=14)
        self.details.grid(row=0, column=1, sticky="nw", padx=10, pady=25)
        buttons(self.frame, [("Принять заказ", self.accept), ("Отклонить заказ", self.reject),
                             ("Отметить вручение", self.delivered), ("Отметить невручение", self.not_delivered)]).pack()
        self.update_lists()

    def mine(self):
        return [o for o in self.orders if o.get("courier") == self.user["login"] and o["status"] in (PEREDAN, V_PUTI)]

    def update_lists(self):
        self.status.config(text="Ваш статус: " + self.user.get("status", "Свободен"))
        self.order_box.delete(0, tk.END)
        for o in self.mine():
            self.order_box.insert(tk.END, "Заказ №%d - %s" % (o["id"], o["status"]))
        self.details.config(text="")

    def show_details(self):
        o = selected(self.order_box, self.mine())
        if o:
            items = "\n".join("  %s - %d шт." % (i["name"], i["quantity"]) for i in o["items"] if i["status"] != "Исключена")
            self.details.config(text="Адрес: %s\nПолучатель: %s\nТелефон: %s\nДата доставки: %s\nОплата: %s\n\nТовары:\n%s"
                                % (o["address"], o["client_fio"], o["phone"], o["delivery_date"], o["payment"], items))

    def order(self, status):
        o = selected(self.order_box, self.mine())
        if not o:
            messagebox.showerror("Ошибка", "Выберите заказ.")
        elif o["status"] != status:
            messagebox.showerror("Ошибка", "Действие недоступно для заказа со статусом «%s»." % o["status"])
            o = None
        return o

    def finish(self, text):
        self.save()
        self.update_lists()
        messagebox.showinfo("Готово", text)

    def accept(self):
        o = self.order(PEREDAN)
        if o:
            o["status"] = V_PUTI
            send_message(self.users, o["client"], "Курьер везёт ваш заказ №%d." % o["id"])
            self.finish("Заказ №%d принят. Статус «В пути»." % o["id"])

    def reject(self):
        o = self.order(PEREDAN)
        if o:
            reason = simpledialog.askstring("Отклонить заказ", "Причина отказа:", parent=self.root)
            if not reason:
                return
            o["status"] = SOBRAN
            o["courier"] = ""
            self.user["status"] = "Свободен"
            send_message(self.users, "Диспетчер", "Курьер %s отклонил заказ №%d: %s." % (self.user["fio"], o["id"], reason))
            self.finish("Заказ возвращён диспетчеру.")

    def delivered(self):
        o = self.order(V_PUTI)
        if o and messagebox.askyesno("Вручение", "Заказ №%d вручён получателю?" % o["id"]):
            o["status"] = DOSTAVLEN   # Изменить статус заказа()
            self.user["status"] = "Свободен"
            send_message(self.users, "Диспетчер", "Заказ №%d доставлен." % o["id"])   # Уведомить диспетчера()
            send_message(self.users, o["client"], "Заказ №%d доставлен. Спасибо за покупку!" % o["id"])
            self.finish("Заказ №%d доставлен." % o["id"])

    def not_delivered(self):
        o = self.order(V_PUTI)
        if not o:
            return
        reasons = ["Клиента нет на месте", "Клиент отказался от заказа", "Клиент отказался от части заказа"]
        k = choose(self.root, "Невручение заказа", "Почему не удалось вручить заказ №%d?" % o["id"], reasons)
        if k is None:
            return
        if messagebox.askyesno("Невручение", "Повторить попытку позже?\n(«Нет» - вернуть заказ на склад)"):
            send_message(self.users, "Диспетчер", "Заказ №%d: %s, курьер повторит попытку позже." % (o["id"], reasons[k]))
            return self.finish("Попробуйте вручить заказ позже.")
        o["status"] = NE_DOSTAVLEN
        o["reason"] = reasons[k]
        self.user["status"] = "Свободен"
        send_message(self.users, "Диспетчер", "Заказ №%d не доставлен: %s. Заказ возвращается на склад." % (o["id"], reasons[k]))
        send_message(self.users, o["client"], "Не удалось вручить заказ №%d. Диспетчер свяжется с вами." % o["id"])
        self.finish("Заказ возвращается на склад, диспетчер уведомлён.")

    def set_location(self):
        if not self.location.get().strip():
            return messagebox.showerror("Ошибка", "Введите местоположение.")
        self.user["location"] = self.location.get().strip() + " (" + now() + ")"   # Обновить местоположение()
        self.save()
        messagebox.showinfo("Готово", "Местоположение обновлено.")


# ======================================================================
# Приложение
# ======================================================================
class App:
    def __init__(self, users, products, orders):
        self.users, self.products, self.orders = users, products, orders
        self.user = None
        self.root = tk.Tk()
        self.root.protocol("WM_DELETE_WINDOW", self.exit)
        self.show_login()

    def show_login(self):
        self.user = None
        LoginWindow(self)

    def open_panel(self, user):
        self.user = user
        panels = {"Администратор": AdminPanel, "Кладовщик": WarehousePanel, "Диспетчер": DispatcherPanel,
                  "Курьер": CourierPanel, "Клиент": ClientPanel}
        panels[user["role"]](self)

    def exit(self):
        # при завершении работы данные записываются в файлы
        save_all(self.users, self.products, self.orders)
        self.root.destroy()

    def run(self):
        self.root.mainloop()
