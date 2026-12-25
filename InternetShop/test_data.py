# test_data.py – тестовые данные (контрольный пример); текущие данные будут заменены
from datetime import datetime, timedelta

from utils import *

TODAY = datetime.now().replace(second=0, microsecond=0)
DAY = lambda d: (TODAY + timedelta(days=d)).strftime("%d.%m.%Y")


def at(days, hour, minute):
    t = (TODAY - timedelta(days=days)).replace(hour=hour, minute=minute)
    return t.strftime("%d.%m.%Y %H:%M")


USERS = [
    {"login": "admin", "password": "admin", "fio": "Смирнова Анна", "role": "Администратор", "contacts": "+7 900 100-00-01"},
    {"login": "sklad", "password": "sklad", "fio": "Петров Иван", "role": "Кладовщик", "contacts": "+7 900 100-00-02"},
    {"login": "disp", "password": "disp", "fio": "Кузнецова Мария", "role": "Диспетчер", "contacts": "+7 900 100-00-03"},
    {"login": "kurier1", "password": "kurier", "fio": "Иванов Алексей", "role": "Курьер", "contacts": "+7 900 100-00-04",
     "status": "Занят", "location": "ул. Новослободская, д. 20 (%s)" % at(0, 11, 40)},
    {"login": "kurier2", "password": "kurier", "fio": "Сидоров Дмитрий", "role": "Курьер", "contacts": "+7 900 100-00-05",
     "status": "Занят", "location": ""},
    {"login": "kurier3", "password": "kurier", "fio": "Новиков Олег", "role": "Курьер", "contacts": "+7 900 100-00-06",
     "status": "Свободен", "location": "Склад, ул. Складочная, д. 1 (%s)" % at(0, 9, 5)},
    {"login": "client", "password": "client", "fio": "Васильев Сергей", "role": "Клиент", "contacts": "+7 900 200-00-01"},
    {"login": "client2", "password": "client", "fio": "Орлова Елена", "role": "Клиент", "contacts": "+7 900 200-00-02"},
    {"login": "client3", "password": "client", "fio": "Ким Павел", "role": "Клиент", "contacts": "+7 900 200-00-03"},
]
for u in USERS:
    u["messages"] = []

PRODUCTS = [
    {"id": 1, "name": "Смартфон Galaxy A35", "category": "Смартфоны", "price": 27990, "quantity": 12},
    {"id": 2, "name": "Смартфон Redmi Note 13", "category": "Смартфоны", "price": 19990, "quantity": 8},
    {"id": 3, "name": "Смартфон realme 12", "category": "Смартфоны", "price": 17490, "quantity": 0},
    {"id": 4, "name": "Наушники AirDots Pro", "category": "Аудио", "price": 3490, "quantity": 25},
    {"id": 5, "name": "Наушники JBL Tune 520", "category": "Аудио", "price": 4990, "quantity": 14},
    {"id": 6, "name": "Колонка JBL Go 3", "category": "Аудио", "price": 3290, "quantity": 9},
    {"id": 7, "name": "Ноутбук Vivobook 15", "category": "Ноутбуки", "price": 54990, "quantity": 5},
    {"id": 8, "name": "Ноутбук IdeaPad Slim 3", "category": "Ноутбуки", "price": 49990, "quantity": 1},
    {"id": 9, "name": "Мышь Logitech M190", "category": "Аксессуары", "price": 990, "quantity": 40},
    {"id": 10, "name": "Клавиатура Defender", "category": "Аксессуары", "price": 1290, "quantity": 22},
    {"id": 11, "name": "Зарядное устройство 20 Вт", "category": "Аксессуары", "price": 1190, "quantity": 30},
]
FIO = {u["login"]: "%s (%s)" % (u["fio"], u["role"]) for u in USERS}
ADDRESS = {"client": "г. Москва, ул. Образцова, д. 9, кв. 12", "client2": "г. Москва, ул. Сущёвский Вал, д. 5, кв. 48",
           "client3": "г. Москва, Олимпийский пр-т, д. 16, кв. 7"}
orders = []


def order(client, delivery_day, status, payment, courier, items, history, reason=""):
    user = find_user(USERS, client)
    o = {"id": len(orders) + 1, "date": history[0][0], "client": client, "client_fio": user["fio"], "address": ADDRESS[client],
         "phone": user["contacts"], "delivery_date": DAY(delivery_day), "status": status, "payment": payment,
         "courier": courier, "reason": reason, "items": [], "history": []}
    for product_id, quantity, item_status in items:
        p = find_product(PRODUCTS, product_id)
        o["items"].append({"product_id": p["id"], "name": p["name"], "price": p["price"], "quantity": quantity, "status": item_status})
    o["cost"] = order_cost(o)
    for time, action, login in history:
        o["history"].append({"time": time, "action": action, "user": FIO.get(login, "Система")})
    orders.append(o)
    return o


def start(days, h, m, client, sum_text=""):
    return [(at(days, h, m), "Заказ оформлен" + sum_text, client), (at(days, h, m + 3), "Заказ оплачен картой *1111", client)]


order("client", -1, DOSTAVLEN, "Оплачен", "kurier1", [(1, 1, "Отобрана"), (4, 2, "Отобрана")],
      start(2, 18, 10, "client") + [(at(1, 9, 30), "Начата сборка заказа на складе", "sklad"),
                                    (at(1, 9, 42), "Заказ собран и ожидает курьера", "sklad"),
                                    (at(1, 10, 5), "Назначен курьер Иванов Алексей, заказ передан в доставку", "disp"),
                                    (at(1, 10, 20), "Курьер принял заказ, заказ в пути", "kurier1"),
                                    (at(1, 12, 47), "Заказ вручён получателю, заказ закрыт", "kurier1")])
order("client2", 0, DOSTAVLEN, "Оплачен", "kurier2", [(9, 1, "Отобрана"), (10, 1, "Отобрана")],
      start(1, 20, 15, "client2") + [(at(0, 8, 50), "Начата сборка заказа на складе", "sklad"),
                                     (at(0, 9, 0), "Заказ собран и ожидает курьера", "sklad"),
                                     (at(0, 9, 12), "Назначен курьер Сидоров Дмитрий, заказ передан в доставку", "disp"),
                                     (at(0, 9, 25), "Курьер принял заказ, заказ в пути", "kurier2"),
                                     (at(0, 10, 58), "Заказ вручён получателю, заказ закрыт", "kurier2")])
order("client3", 0, V_PUTI, "Оплачен", "kurier1", [(7, 1, "Отобрана"), (9, 1, "Отобрана")],
      start(1, 15, 40, "client3") + [(at(0, 9, 5), "Начата сборка заказа на складе", "sklad"),
                                     (at(0, 9, 20), "Заказ собран и ожидает курьера", "sklad"),
                                     (at(0, 10, 30), "Назначен курьер Иванов Алексей, заказ передан в доставку", "disp"),
                                     (at(0, 10, 45), "Курьер принял заказ, заказ в пути", "kurier1")])
order("client", 0, PEREDAN, "Оплачен", "kurier2", [(5, 1, "Отобрана")],
      start(1, 21, 5, "client") + [(at(0, 10, 0), "Начата сборка заказа на складе", "sklad"),
                                   (at(0, 10, 10), "Заказ собран и ожидает курьера", "sklad"),
                                   (at(0, 11, 15), "Назначен курьер Сидоров Дмитрий, заказ передан в доставку", "disp")])
order("client2", 0, NE_DOSTAVLEN, "Оплачен", "", [(6, 1, "Отобрана")],
      start(1, 12, 30, "client2") + [(at(0, 8, 30), "Начата сборка заказа на складе", "sklad"),
                                     (at(0, 8, 40), "Заказ собран и ожидает курьера", "sklad"),
                                     (at(0, 8, 55), "Назначен курьер Новиков Олег, заказ передан в доставку", "disp"),
                                     (at(0, 9, 0), "Курьер принял заказ, заказ в пути", "kurier3"),
                                     (at(0, 10, 15), "Заказ не вручён (Клиента нет на месте), возвращается на склад", "kurier3")],
      reason="Клиента нет на месте")
order("client3", 1, SOBRAN, "Оплачен", "", [(2, 1, "Отобрана"), (11, 1, "Отобрана")],
      start(0, 9, 10, "client3") + [(at(0, 11, 0), "Начата сборка заказа на складе", "sklad"),
                                    (at(0, 11, 20), "Заказ собран и ожидает курьера", "sklad")])
order("client", 1, SBORKA, "Оплачен", "", [(8, 2, "Нехватка"), (9, 1, "Отобрана")],
      start(0, 10, 5, "client") + [(at(0, 11, 30), "Начата сборка заказа на складе", "sklad"),
                                   (at(0, 11, 33), "Товар «Мышь Logitech M190» (1 шт.) отобран со склада", "sklad"),
                                   (at(0, 11, 36), "Не хватает товара «Ноутбук IdeaPad Slim 3»: есть 1 из 2 шт., обращение к диспетчеру", "sklad")])
orders[-1]["items"][0]["available"] = 1
order("client2", 1, OPLACHEN, "Оплачен", "", [(1, 1, "Ожидает отбора"), (5, 1, "Ожидает отбора")], start(0, 11, 45, "client2"))
order("client3", 2, OFORMLEN, "Не оплачен", "", [(10, 2, "Ожидает отбора")], start(0, 12, 0, "client3")[:1])
order("client", 2, OTMENEN, "Возвращён", "", [(2, 1, "Ожидает отбора")],
      start(1, 13, 0, "client") + [(at(1, 16, 20), "Заказ отменён: клиент отказался от заказа, оплата возвращена клиенту", "client")])

for o in orders:
    o["history"][0]["action"] = "Заказ оформлен на сумму %d руб., доставка %s" % (o["cost"], o["delivery_date"])

send_message(USERS, "Диспетчер", "Кладовщик: в заказе №7 не хватает товара «Ноутбук IdeaPad Slim 3» (есть 1 из 2 шт.). Нужно решение.")
send_message(USERS, "Диспетчер", "Заказ №5 не доставлен: Клиента нет на месте. Заказ возвращается на склад.")
send_message(USERS, "Диспетчер", "Заказ №6 собран и ожидает курьера.")
send_message(USERS, "Кладовщик", "Новый оплаченный заказ №8 ожидает сборки.")
send_message(USERS, "kurier2", "Вам назначен заказ №4. Адрес: %s." % ADDRESS["client"])
send_message(USERS, "client", "Заказ №1 доставлен. Спасибо за покупку!")
send_message(USERS, "client", "Заказ №4 передан курьеру Сидоров Дмитрий.")
send_message(USERS, "client2", "Не удалось вручить заказ №5. Диспетчер свяжется с вами.")
send_message(USERS, "client3", "Курьер везёт ваш заказ №3.")

if __name__ == "__main__":
    save_all(USERS, PRODUCTS, orders)
    print("Тестовые данные записаны: пользователей %d, товаров %d, заказов %d." % (len(USERS), len(PRODUCTS), len(orders)))
