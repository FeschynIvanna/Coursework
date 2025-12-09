import sqlite3
import os
print(os.path.abspath("mydb.sqlite"))


conn = sqlite3.connect("mydb.sqlite")
cursor = conn.cursor()

# Показати всі таблиці
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print("Tables in database:")
for t in tables:
    print("-", t[0])



conn.close()
