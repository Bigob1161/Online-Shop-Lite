# courier_panel.py – окно курьера: доставка заказов
import tkinter as tk
from tkinter import messagebox

from utils import *
from dialogs import FONT, choose, ask_text, make_list, selected, buttons
from panel import Panel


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
        buttons(self.frame, [("Принять заказ", self.accept), ("Отклонить заказ", self.reject), ("Отметить вручение", self.delivered), ("Отметить невручение", self.not_delivered)]).pack()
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
            self.log(o, "Курьер принял заказ, заказ в пути")
            send_message(self.users, o["client"], "Курьер везёт ваш заказ №%d." % o["id"])
            self.finish("Заказ №%d принят. Статус «В пути»." % o["id"])

    def reject(self):
        o = self.order(PEREDAN)
        if o:
            reason = ask_text(self.root, "Отклонить заказ", "Причина отказа:")
            if not reason:
                return
            o["status"] = SOBRAN
            o["courier"] = ""
            self.user["status"] = "Свободен"
            self.log(o, "Курьер отклонил заказ: " + reason)
            send_message(self.users, "Диспетчер", "Курьер %s отклонил заказ №%d: %s." % (self.user["fio"], o["id"], reason))
            self.finish("Заказ возвращён диспетчеру.")

    def delivered(self):
        o = self.order(V_PUTI)
        if o and messagebox.askyesno("Вручение", "Заказ №%d вручён получателю?" % o["id"]):
            o["status"] = DOSTAVLEN
            self.user["status"] = "Свободен"
            self.log(o, "Заказ вручён получателю, заказ закрыт")
            send_message(self.users, "Диспетчер", "Заказ №%d доставлен." % o["id"])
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
            self.log(o, "Не удалось вручить заказ (%s), курьер повторит попытку позже" % reasons[k])
            send_message(self.users, "Диспетчер", "Заказ №%d: %s, курьер повторит попытку позже." % (o["id"], reasons[k]))
            return self.finish("Попробуйте вручить заказ позже.")
        o["status"] = NE_DOSTAVLEN
        o["reason"] = reasons[k]
        self.log(o, "Заказ не вручён (%s), возвращается на склад" % reasons[k])
        self.user["status"] = "Свободен"
        send_message(self.users, "Диспетчер", "Заказ №%d не доставлен: %s. Заказ возвращается на склад." % (o["id"], reasons[k]))
        send_message(self.users, o["client"], "Не удалось вручить заказ №%d. Диспетчер свяжется с вами." % o["id"])
        self.finish("Заказ возвращается на склад, диспетчер уведомлён.")

    def set_location(self):
        if not self.location.get().strip():
            return messagebox.showerror("Ошибка", "Введите местоположение.")
        self.user["location"] = self.location.get().strip() + " (" + now() + ")"
        self.save()
        messagebox.showinfo("Готово", "Местоположение обновлено.")
