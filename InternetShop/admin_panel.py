# admin_panel.py – окно администратора: товары и сотрудники
import tkinter as tk
from tkinter import messagebox
from datetime import datetime

from utils import *
from dialogs import form, make_list, selected, buttons
from orders_window import AllOrdersWindow
from panel import Panel


class AdminPanel(Panel):
    def __init__(self, app):
        super().__init__(app, "Окно администратора")
        body = tk.Frame(self.frame)
        body.pack(fill=tk.X, pady=10)
        left, self.product_box = make_list(body, "Список товаров", 55)
        left.grid(row=0, column=0, padx=5, sticky="nsew")
        buttons(body, [("Добавить товар", self.add_product), ("Изменить товар", self.edit_product),("Удалить товар", self.delete_product)]).grid(row=1, column=0)
        right, self.user_box = make_list(body, "Список сотрудников", 55)
        right.grid(row=0, column=1, padx=5, sticky="nsew")
        buttons(body, [("Добавить сотрудника", self.add_employee), ("Изменить сотрудника", self.edit_employee), ("Удалить сотрудника", self.delete_employee)]).grid(row=1, column=1)
        buttons(self.frame, [("Все заказы", lambda: AllOrdersWindow(self.root, self.orders, self.users)),("Сохранить данные", self.save_data)]).pack(pady=5)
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
            values = form(self.root, title, [("Название", values[0], False), ("Категория", values[1], False),("Цена, руб.", values[2], False), ("Количество", values[3], False)])
            if values is None:
                return None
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
            self.products.append({"id": new_id(self.products), "name": values[0], "category": values[1],"price": int(values[2]), "quantity": int(values[3])})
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
            values = form(self.root, "Добавление сотрудника", [("ФИО", values[0], False), ("Телефон", values[1], False),("Логин", values[2], False),("Должность (Администратор, Кладовщик, Диспетчер, Курьер)", values[3], False)])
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
        password = str(datetime.now().microsecond % 9000 + 1000) + values[2][:2]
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
        values = form(self.root, "Изменение сотрудника", [("ФИО", u["fio"], False), ("Телефон", u["contacts"], False), ("Должность", u["role"], False), ("Пароль", u["password"], False)])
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
