import sqlite3

conn = sqlite3.connect('data/database.sqlite')

cursor = conn.cursor()

print("Database connected successfully!")

cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")

tables = cursor.fetchall()

print(tables)

cursor.execute("PRAGMA table_info(Match);")

columns = cursor.fetchall()

print(columns)

cursor.execute("SELECT COUNT(*) FROM Match;")

count = cursor.fetchone()

print("Total matches:", count[0])

cursor.execute("SELECT * FROM Match LIMIT 5;")

rows = cursor.fetchall()

for row in rows:
    print(row)

# Count missing values in each column

cursor.execute("PRAGMA table_info(Match);")
columns = cursor.fetchall()

for column in columns:
    name = column[1]

    cursor.execute(f"SELECT COUNT(*) FROM Match WHERE {name} IS NULL;")
    missing = cursor.fetchone()[0]

    print(name, ":", missing)

conn.close()