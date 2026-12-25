# utils.py – работа с файлами данных и общие функции
import json
import os
from datetime import datetime

FOLDER = os.path.dirname(os.path.abspath(__file__))

# Статусы заказа
OFORMLEN = "Оформлен"
OPLACHEN = "Оплачен"
SBORKA = "Сборка"
SOBRAN = "Собран"
PEREDAN = "Передан в доставку"
V_PUTI = "В пути"
DOSTAVLEN = "Доставлен"
NE_DOSTAVLEN = "Не доставлен"
OTMENEN = "Отменён"


# Чтение и запись файлов
def load(name):
    try:
        with open(os.path.join(FOLDER, name), "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


def save(name, data):
    with open(os.path.join(FOLDER, name), "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def load_users():
    return load("users.json")


def load_products():
    return load("products.json")


def load_orders():
    return load("orders.json")


def save_users(users):
    save("users.json", users)


def save_products(products):
    save("products.json", products)


def save_orders(orders):
    save("orders.json", orders)


def save_all(users, products, orders):
    save_users(users)
    save_products(products)
    save_orders(orders)


def now():
    return datetime.now().strftime("%d.%m.%Y %H:%M")


def new_id(items):
    return max([item["id"] for item in items], default=0) + 1


# Общие функции
def find_user(users, login):
    for user in users:
        if user["login"] == login:
            return user
    return None


def find_product(products, product_id):
    for product in products:
        if product["id"] == product_id:
            return product
    return None


def send_message(users, to, text):
    for user in users:
        if user["login"] == to or user["role"] == to:
            user.setdefault("messages", []).append(now() + "  " + text)


def order_cost(order):
    return sum(item["price"] * item["quantity"] for item in order["items"] if item["status"] != "Исключена")


def check_card(number, date, cvv):
    number = number.replace(" ", "")
    if len(number) != 16 or not number.isdigit():
        return "Номер карты должен содержать 16 цифр."
    total = 0
    for i, digit in enumerate(reversed(number)):
        d = int(digit)
        if i % 2 == 1:
            d = d * 2
            if d > 9:
                d = d - 9
        total += d
    if total % 10 != 0:
        return "Номер карты введён с ошибкой."
    if len(date) != 5 or date[2] != "/" or not (date[:2] + date[3:]).isdigit() or not 1 <= int(date[:2]) <= 12:
        return "Срок действия укажите в формате ММ/ГГ."
    if (2000 + int(date[3:]), int(date[:2])) < (datetime.now().year, datetime.now().month):
        return "Срок действия карты истёк."
    if len(cvv) != 3 or not cvv.isdigit():
        return "CVV - три цифры на обратной стороне карты."
    if number == "4000000000000002":
        return "Банк отклонил операцию."
    return ""


def add_history(order, action, user=None):
    who = "%s (%s)" % (user["fio"], user["role"]) if user else "Система"
    order.setdefault("history", []).append({"time": now(), "action": action, "user": who})


def last_action(order):
    history = order.get("history", [])
    return history[-1]["time"] + " - " + history[-1]["action"] if history else ""


def cancel_order(order, products, users, reason, user=None):
    for item in order["items"]:
        if item["status"] != "Исключена":
            product = find_product(products, item["product_id"])
            if product:
                product["quantity"] += item["quantity"]
    text = "Заказ №%d отменён (%s)." % (order["id"], reason)
    if order["payment"] == "Оплачен":
        order["payment"] = "Возвращён"
        text += " Оплата %d руб. возвращена на карту." % order["cost"]
    order["status"] = OTMENEN
    add_history(order, "Заказ отменён: " + reason + (", оплата возвращена клиенту" if order["payment"] == "Возвращён" else ""), user)
    free_courier(order, users)
    send_message(users, order["client"], text)
    send_message(users, "Диспетчер", text)


def free_courier(order, users):
    courier = find_user(users, order.get("courier", ""))
    if courier:
        courier["status"] = "Свободен"
