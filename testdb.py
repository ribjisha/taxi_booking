from database1 import connect_db

db=connect_db()

if db:
    print("Database connection established successfully.")
    db.close()

