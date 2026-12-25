# app.py – главный класс программы App: открытие окна входа и окна роли
import tkinter as tk

from utils import *
from login_window import LoginWindow
from admin_panel import AdminPanel
from client_panel import ClientPanel
from warehouse_panel import WarehousePanel
from dispatcher_panel import DispatcherPanel
from courier_panel import CourierPanel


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
        panels = {"Администратор": AdminPanel, "Кладовщик": WarehousePanel, "Диспетчер": DispatcherPanel, "Курьер": CourierPanel, "Клиент": ClientPanel}
        panels[user["role"]](self)
    def exit(self):
        save_all(self.users, self.products, self.orders)
        self.root.destroy()

    def run(self):
        self.root.mainloop()
