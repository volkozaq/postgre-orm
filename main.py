import sqlalchemy
import psycopg2
import os
from sql_models import *
from sql_models import create_tables
from dotenv import load_dotenv
from sqlalchemy.orm import sessionmaker
from sqlalchemy import inspect
import json




load_dotenv()
my_login = os.getenv('MY_LOGIN')
my_password = os.getenv('MY_PASSWORD')
my_location = os.getenv('MY_LOCATION')
my_port = os.getenv('MY_PORT')
my_db = os.getenv('MY_DB')
DSN = f'postgresql://{my_login}:{my_password}@{my_location}:{my_port}/{my_db}'
engine = sqlalchemy.create_engine(DSN)
create_tables(engine)

insp = inspect(engine)
db_tables = insp.get_table_names()

# session
Session = sessionmaker(bind=engine)
session = Session()


with open(r"tests_data.json", encoding="utf-8") as f:
    json_data = json.load(f)

for item in json_data:
    table = item.get('model')
    field = item.get('fields')
    field_items = field.items()
    for tables in db_tables:
        if table in tables:
            class_name = table.capitalize()
            instance = globals().get(class_name)
            obj = instance()
            ins_row = instance(**field)
            session.add(ins_row)
            session.commit()
s = str(input('Enter publisher name or id: '))
q = session.query(Publisher).all()
result_check = 0
for i in q:
    if s == str(i.id):
        result_check += 1
        subq = session.query(Publisher.name, Book.title, Book.id).join(Book.publisher).filter(
            Publisher.id == i.id).subquery("first_join")
        q_sel = session.query(subq.c.title, Shop.name, Sale.price, Sale.date_sale, subq.c.name, ).join(Stock.shop).join(
            Sale, Sale.id_stock == Stock.id).join(subq, Stock.id_book == subq.c.id)
    elif s == str(i.name):
        result_check += 1
        subq = session.query(Publisher.name, Book.title, Book.id).join(Book.publisher).filter(
            Publisher.name == i.name).subquery("first_join")
        q_sel = session.query(subq.c.title, Shop.name, Sale.price, Sale.date_sale, subq.c.name, ).join(Stock.shop).join(
            Sale, Sale.id_stock == Stock.id).join(subq, Stock.id_book == subq.c.id)
    else:
        pass
if result_check != 0:
    for qs in q_sel.all():
        print(qs)
else:
    print('No such publisher found.')


session.close()