# dispatcher_panel.py – окно диспетчера: распределение заказов и слежение за доставкой
import tkinter as tk
from tkinter import messagebox
from datetime import datetime

from utils import *
from dialogs import choose, ask_text, make_list, selected, buttons
from orders_window import order_details, AllOrdersWindow
from panel import Panel


class DispatcherPanel(Panel):
    def __init__(self, app):
        super().__init__(app, "Окно диспетчера")
        body = tk.Frame(self.frame)
        body.pack(fill=tk.X, pady=10)
        left, self.order_box = make_list(body, "Заказы", 62, 16)
        left.grid(row=0, column=0, padx=5, sticky="nsew")
        right, self.courier_box = make_list(body, "Курьеры", 45, 16)
        right.grid(row=0, column=1, padx=5, sticky="nsew")
        buttons(self.frame, [("Назначить курьера", self.assign), ("Слежение за доставкой", self.track), ("Связаться с клиентом", self.contact_client), ("Связаться с курьером", self.contact_courier)]).pack()
        buttons(self.frame, [("Решение по нехватке товара", self.decide), ("Повторить доставку", self.redeliver), ("Отменить заказ", self.cancel), ("Обновить", self.update_lists)]).pack()
        buttons(self.frame, [("Все заказы и история", lambda: AllOrdersWindow(self.root, self.orders, self.users)), ("Подробнее о заказе", self.details)]).pack()
        self.update_lists()

    def active(self):
        return [o for o in self.orders if o["status"] not in (DOSTAVLEN, OTMENEN)]

    def couriers(self):
        return [u for u in self.users if u["role"] == "Курьер"]

    def details(self):
        o = self.order()
        if o:
            order_details(self.root, o, self.users)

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
        if not any(c.get("status") == "Свободен" for c in self.couriers()):
            return messagebox.showwarning("Нет свободных курьеров", "Свободных курьеров нет. Заказ остаётся в очереди.")
        c = selected(self.courier_box, self.couriers())
        if not c:
            return messagebox.showerror("Ошибка", "Выберите курьера.")
        if c.get("status") != "Свободен":
            return messagebox.showerror("Курьер занят", "Курьер %s занят. Выберите другого курьера." % c["fio"])
        o["courier"] = c["login"]
        o["status"] = PEREDAN
        c["status"] = "Занят"
        self.log(o, "Назначен курьер %s, заказ передан в доставку" % c["fio"])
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
            if messagebox.askyesno("Нет данных", "Заказ №%d: %s.\nНет данных о местоположении курьера %s.\n\n" "Назначить заказ другому курьеру?\n(«Нет» - связаться с курьером)" % (o["id"], o["status"], c["fio"])):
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
        self.log(o, "Заказ снят с курьера %s (нет данных о местоположении)" % old["fio"])
        self.update_lists()
        messagebox.showinfo("Переназначение", "Выберите другого свободного курьера в списке и нажмите «Назначить курьера».")
        send_message(self.users, old["login"], "Заказ №%d передан другому курьеру." % o["id"])
        o["courier"] = ""
        self.save()
        self.update_lists()

    def contact_client(self):
        o = self.order()
        if o:
            text = ask_text(self.root, "Связаться с клиентом", "Сообщение клиенту (заказ №%d, тел. %s):" % (o["id"], o["phone"]))
            if text:
                send_message(self.users, o["client"], "Диспетчер по заказу №%d: %s" % (o["id"], text))
                self.save()

    def contact_courier(self, o=None):
        c = selected(self.courier_box, self.couriers())
        if o:
            c = find_user(self.users, o["courier"])
        if not c:
            return messagebox.showerror("Ошибка", "Выберите курьера.")
        text = ask_text(self.root, "Связаться с курьером", "Сообщение курьеру %s (тел. %s):" % (c["fio"], c["contacts"]))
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
        k = choose(self.root, "Решение по заказу №%d" % o["id"], "Не хватает товара «%s»: на складе %d из %d шт.\nВыберите решение:" % (item["name"], item["available"], item["quantity"]), ["Заменить аналогичным товаром", "Уменьшить количество до %d шт." % item["available"], "Исключить позицию из заказа"])
        if k is None:
            return
        product = find_product(self.products, item["product_id"])
        old_cost = o["cost"]
        if k == 0:
            analogs = [p for p in self.products if p["id"] != item["product_id"] and p["quantity"] >= item["quantity"] and (not product or p["category"] == product["category"])]
            if not analogs:
                return messagebox.showerror("Ошибка", "Аналогичных товаров на складе нет. Выберите другое решение.")
            n = choose(self.root, "Замена товара", "Выберите товар для замены:", ["%s - %d руб." % (a["name"], a["price"]) for a in analogs])
            if n is None:
                return
            new = analogs[n]
            new["quantity"] -= item["quantity"]
            o["items"].append({"product_id": new["id"], "name": new["name"], "price": min(new["price"], item["price"]), "quantity": item["quantity"], "status": "Ожидает отбора"})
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
            product["quantity"] = item["available"] if item["status"] == "Исключена" else 0
        o["cost"] = order_cost(o)
        if o["payment"] == "Оплачен" and o["cost"] < old_cost:
            text += ", разница %d руб. возвращена клиенту" % (old_cost - o["cost"])
        self.log(o, "Решение по нехватке товара: " + text)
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
        date = ask_text(self.root, "Повторная доставка", "Причина невручения: %s\nНовая дата доставки (ДД.ММ.ГГГГ):" % o["reason"])
        if not date:
            return
        try:
            datetime.strptime(date, "%d.%m.%Y")
        except ValueError:
            return messagebox.showerror("Ошибка", "Дата указана неверно.")
        o["delivery_date"] = date
        self.log(o, "Назначена повторная доставка на %s" % date)
        self.save()
        self.assign(o)

    def cancel(self):
        o = self.order()
        if not o:
            return
        if o["status"] in (PEREDAN, V_PUTI):
            return messagebox.showerror("Ошибка", "Заказ находится у курьера.")
        if messagebox.askyesno("Отмена заказа", "Отменить заказ №%d? Товары вернутся на склад, оплата - клиенту." % o["id"]):
            cancel_order(o, self.products, self.users, "отменён диспетчером", self.user)
            self.save()
            self.update_lists()
