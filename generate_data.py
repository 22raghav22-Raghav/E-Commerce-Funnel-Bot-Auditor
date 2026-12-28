# Makes fake website logs, because real company logs are private.
import csv
import random
from datetime import datetime, timedelta

random.seed(42)  # same data every time
START = datetime(2026, 12, 1)
PAGES = ["home", "product", "cart", "checkout", "payment"]
rows = []
txn = 1000


def add(user, ip, time, page, status, txn_id=""):
    rows.append([user, ip, time.strftime("%Y-%m-%d %H:%M:%S"), page, status, txn_id])


# 1. Normal users
while len(rows) < 100000:
    number = random.randint(1, 5000)
    user = "U" + str(number)
    ip = "10.0." + str(number // 250) + "." + str(number % 250)
    time = START + timedelta(seconds=random.randint(0, 7 * 24 * 3600 - 1000))

    for page in PAGES:
        status = 500 if random.random() < 0.02 else 200
        txn_id = ""
        if page == "payment" and status == 200:
            txn += 1
            txn_id = "T" + str(txn)
        add(user, ip, time, page, status, txn_id)
        if status == 500 or random.random() < 0.35:  # user leaves
            break
        time += timedelta(seconds=random.randint(10, 60))

# 2. Bots: 30 requests in 30 seconds
for b in range(1, 6):
    time = START + timedelta(days=b, hours=3)
    for i in range(30):
        add("BOT" + str(b), "99.99.99." + str(b), time + timedelta(seconds=i), "product", 200)

# 3. Broken journeys: payment without cart or checkout
for i in range(1, 21):
    add("X" + str(i), "10.9.9." + str(i), START + timedelta(hours=i), "payment", 200, "TX" + str(i))

# 4. Duplicate transaction IDs
paid = [r for r in rows if r[5] != ""]
for r in random.sample(paid, 15):
    rows.append(r.copy())

rows.sort(key=lambda r: r[2])  # logs arrive in time order

with open("logs.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["user_id", "ip", "timestamp", "page", "status", "transaction_id"])
    writer.writerows(rows)

print("Created logs.csv with", len(rows), "rows")
