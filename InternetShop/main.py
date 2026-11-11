# main.py - запуск программы «Интернет-магазин. Доставка товаров»
from gui import App
from utils import load_users, load_products, load_orders


def main():
    users = load_users()        # Загружаем пользователей
    products = load_products()  # Загружаем товары
    orders = load_orders()      # Загружаем заказы
    App(users, products, orders).run()   # Открываем окно авторизации


if __name__ == "__main__":
    main()
