# main.py – запуск программы «Интернет-магазин. Доставка товаров»
from app import App
from utils import load_users, load_products, load_orders


def main():
    users = load_users()
    products = load_products()
    orders = load_orders()
    App(users, products, orders).run()


if __name__ == "__main__":
    main()
