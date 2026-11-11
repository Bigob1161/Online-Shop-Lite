# utils.py - работа с файлами данных и общие функции (компонент «Хранение данных»)
import json
import os
from datetime import datetime

FOLDER = os.path.dirname(os.path.abspath(__file__))

# Статусы заказа (диаграмма состояний)
OFORMLEN = "Оформлен"
OPLACHEN = "Оплачен"
SBORKA = "Сборка"
SOBRAN = "Собран"
PEREDAN = "Передан в доставку"
V_PUTI = "В пути"
DOSTAVLEN = "Доставлен"
NE_DOSTAVLEN = "Не доставлен"
OTMENEN = "Отменён"


# ---------- загрузка и сохранение файлов ----------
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


# ---------- общие функции ----------
def now():
    return datetime.now().strftime("%d.%m.%Y %H:%M")


def new_id(items):
    return max([item["id"] for item in items], default=0) + 1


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
    """Отправить сообщение пользователю (to = логин) или всем пользователям роли (to = роль)."""
    for user in users:
        if user["login"] == to or user["role"] == to:
            user.setdefault("messages", []).append(now() + "  " + text)


def order_cost(order):
    """Рассчитать стоимость заказа (исключённые позиции не учитываются)."""
    return sum(item["price"] * item["quantity"] for item in order["items"] if item["status"] != "Исключена")


def check_card(number, date, cvv):
    """Проверка данных банковской карты (учебная оплата). Возвращает текст ошибки или пустую строку."""
    number = number.replace(" ", "")
    if len(number) != 16 or not number.isdigit():
        return "Номер карты должен содержать 16 цифр."
    # алгоритм Луна - проверка правильности номера карты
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
        return "Оплата не прошла: банк отклонил операцию."
    return ""


def cancel_order(order, products, users, reason):
    """Отмена заказа: товары возвращаются на склад, оплата возвращается клиенту."""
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
    free_courier(order, users)
    send_message(users, order["client"], text)
    send_message(users, "Диспетчер", text)


def free_courier(order, users):
    courier = find_user(users, order.get("courier", ""))
    if courier:
        courier["status"] = "Свободен"
