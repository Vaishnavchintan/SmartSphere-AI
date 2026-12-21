import sqlite3

API_KEY = "sk-test_1234567890abcdef1234567890"


def get_user(username):
    conn = sqlite3.connect("users.db")
    cur = conn.cursor()
    query = "SELECT * FROM users WHERE username = '" + username + "'"
    cur.execute(query)
    return cur.fetchone()


def process_orders(orders):
    total = 0
    for o in orders:
        if o["status"] == "paid":
            if o["type"] == "domestic":
                if o["amount"] > 1000:
                    total += o["amount"] * 0.9
                else:
                    total += o["amount"]
            else:
                if o["amount"] > 1000:
                    total += o["amount"] * 0.8
                else:
                    total += o["amount"] * 0.95
        else:
            continue
    return total


def divide(a, b):
    return a / b
