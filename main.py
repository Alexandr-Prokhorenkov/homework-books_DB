import os
import json
from datetime import datetime

import sqlalchemy as sq
from sqlalchemy.orm import sessionmaker

from models import create_tables, Publisher, Book, Shop, Stock, Sale


DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "Antinew-1981")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "books_db")

DSN = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

def load_fixtures(session, path="fixtures/tests_data.json"):
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    model_map = {
        "publisher": Publisher,
        "book": Book,
        "shop": Shop,
        "stock": Stock,
        "sale": Sale,
    }

    for record in data:
        model_name = record["model"]
        pk = record["pk"]
        fields = record["fields"]

        if model_name == "sale":
            fields["date_sale"] = datetime.strptime(fields["date_sale"], "%Y-%m-%d").date()

        obj = model_map[model_name](id=pk, **fields)
        session.add(obj)

    session.commit()

def get_sales_by_publisher(session, publisher_value):
    query = (
        session.query(Book.title, Shop.name, Sale.price, Sale.date_sale)
        .select_from(Sale)
        .join(Stock, Sale.id_stock == Stock.id)
        .join(Book, Stock.id_book == Book.id)
        .join(Publisher, Book.id_publisher == Publisher.id)
        .join(Shop, Stock.id_shop == Shop.id)
    )

    if publisher_value.isdigit():
        query = query.filter(Publisher.id == int(publisher_value))
    else:
        query = query.filter(Publisher.name == publisher_value)

    query = query.order_by(Sale.date_sale.desc())

    return query.all()

def main():
    engine = sq.create_engine(DSN)
    create_tables(engine)

    Session = sessionmaker(bind=engine)
    session = Session()

    answer = input("Загрузить тестовые данные из fixtures/tests_data.json? (y/n): ").strip().lower()
    if answer == "y":
        load_fixtures(session)

    publisher_value = input("Введите имя или id издателя: ").strip()
    result = get_sales_by_publisher(session, publisher_value)

    if not result:
        print("По вашему запросу ничего не найдено.")
    else:
        for title, shop_name, price, date_sale in result:
            print(f"{title} | {shop_name} | {price} | {date_sale.strftime('%d-%m-%Y')}")

    session.close()


if __name__ == "__main__":
    main()
