# login_window.py – окно входа в систему и регистрации
import tkinter as tk
from tkinter import messagebox

from utils import *
from dialogs import FONT, form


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
        user = find_user(self.app.users, self.login.get().strip())
        if not user or user["password"] != self.password.get():
            messagebox.showerror("Ошибка", "Неверный логин или пароль. Повторите ввод.")
            self.password.delete(0, tk.END)
            return
        self.app.root.unbind("<Return>")
        self.frame.destroy()
        self.app.open_panel(user)

    def register(self):
        values = ["", "", "", ""]
        while True:
            values = form(self.app.root, "Регистрация", [("ФИО", values[0], False), ("Телефон", values[1], False), ("Логин", values[2], False), ("Пароль", values[3], True)], "Зарегистрироваться")
            if values is None:
                return
            fio, phone, login, password = values
            if not all(values):
                messagebox.showerror("Ошибка", "Не все поля заполнены.")
            elif find_user(self.app.users, login):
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
