import csv
from datetime import datetime

PAGES = ["home", "product", "cart", "checkout", "payment"]


def read_logs(filename):
    logs = []
    with open(filename) as f:
        for row in csv.DictReader(f):
            row["time"] = datetime.strptime(row["timestamp"], "%Y-%m-%d %H:%M:%S")
            logs.append(row)
    logs.sort(key=lambda r: r["time"])
    return logs


# HASHMAP: key -> list of that key's rows
def group_by(logs, column):
    groups = {}
    for row in logs:
        key = row[column]
        if key not in groups:
            groups[key] = []
        groups[key].append(row)
    return groups


# SLIDING WINDOW: more than 10 requests inside 60 seconds
def find_bots(logs):
    bots = {}  # ip -> biggest count seen in one window
    for ip, rows in group_by(logs, "ip").items():
        left = 0
        for right in range(len(rows)):
            while (rows[right]["time"] - rows[left]["time"]).total_seconds() >= 60:
                left += 1
            count = right - left + 1
            if count > 10:
                bots[ip] = max(count, bots.get(ip, 0))
    return bots


# SET: unique users on each page
def unique_users_per_page(logs):
    users = {}
    for page in PAGES:
        users[page] = set()
    for row in logs:
        users[row["page"]].add(row["user_id"])
    return users


# SET: have we seen this transaction ID before?
def find_duplicates(logs):
    seen = set()
    duplicates = set()
    for row in logs:
        txn = row["transaction_id"]
        if txn == "":
            continue
        if txn in seen:
            duplicates.add(txn)
        seen.add(txn)
    return duplicates


# Drop-off: the furthest page each user ever reached
# Broken journey: paid without visiting cart and checkout first
def check_journeys(users):
    drop_off = {}
    for page in PAGES:
        drop_off[page] = 0
    broken = []
    for user, rows in users.items():
        visited = set()
        is_broken = False
        for row in rows:
            page = row["page"]
            if page == "payment" and ("cart" not in visited or "checkout" not in visited):
                is_broken = True
            visited.add(page)
        if is_broken:
            broken.append(user)
        furthest = max(PAGES.index(p) for p in visited)
        drop_off[PAGES[furthest]] += 1
    return drop_off, broken


# Streak: most days in a row that a user was active
def longest_streaks(users):
    streaks = {}
    for user, rows in users.items():
        days = set()
        for row in rows:
            days.add(row["time"].toordinal())  # date as a number
        best = 0
        for day in days:
            if day - 1 not in days:  # a streak starts here
                length = 1
                while day + length in days:
                    length += 1
                best = max(best, length)
        streaks[user] = best
    return streaks


# HASHMAP: count requests in each hour
def peak_hours(logs):
    counts = {}
    for row in logs:
        hour = row["timestamp"][:13] + ":00"
        counts[hour] = counts.get(hour, 0) + 1
    return sorted(counts.items(), key=lambda x: x[1], reverse=True)[:5]


def main():
    logs = read_logs("logs.csv")
    users = group_by(logs, "user_id")

    bots = find_bots(logs)
    page_users = unique_users_per_page(logs)
    duplicates = find_duplicates(logs)
    drop_off, broken = check_journeys(users)
    streaks = longest_streaks(users)
    peaks = peak_hours(logs)

    report = [["section", "item", "value"]]
    report.append(["summary", "total rows", len(logs)])
    report.append(["summary", "total users", len(users)])
    for page in PAGES:
        report.append(["unique users", page, len(page_users[page])])
    for page in PAGES[:-1]:  # payment means they finished
        report.append(["dropped off at", page, drop_off[page]])
    for ip, count in bots.items():
        report.append(["bot ip (max requests in 60s)", ip, count])
    for txn in sorted(duplicates):
        report.append(["duplicate transaction", txn, ""])
    for user in broken:
        report.append(["broken journey", user, ""])
    top = sorted(streaks.items(), key=lambda x: x[1], reverse=True)[:5]
    for user, days in top:
        report.append(["top streak (days)", user, days])
    for hour, count in peaks:
        report.append(["peak hour", hour, count])

    with open("report.csv", "w", newline="") as f:
        csv.writer(f).writerows(report)

    print("Rows:", len(logs), "| Users:", len(users))
    print("Bot IPs:", list(bots))
    print("Duplicate transactions:", len(duplicates))
    print("Broken journeys:", len(broken))
    print("Drop-off:", drop_off)
    print("Busiest hour:", peaks[0])
    print("Full report saved in report.csv")


if __name__ == "__main__":
    main()
