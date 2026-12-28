# Same job two ways: count the requests of each user.
import time
from analyzer import read_logs


def slow_count(logs):  # O(N^2): for every row, scan every row
    result = {}
    for a in logs:
        count = 0
        for b in logs:
            if a["user_id"] == b["user_id"]:
                count += 1
        result[a["user_id"]] = count
    return result


def fast_count(logs):  # O(N): one pass with a hashmap
    result = {}
    for row in logs:
        user = row["user_id"]
        result[user] = result.get(user, 0) + 1
    return result


def measure(function, data):
    start = time.perf_counter()
    answer = function(data)
    return answer, time.perf_counter() - start


logs = read_logs("logs.csv")

for size in [1000, 2000, 4000]:
    slow_answer, slow_time = measure(slow_count, logs[:size])
    fast_answer, fast_time = measure(fast_count, logs[:size])
    print(size, "rows | slow:", round(slow_time, 3), "s | fast:", round(fast_time, 5),
          "s | same answer:", slow_answer == fast_answer)

_, full_time = measure(fast_count, logs)
estimate = slow_time * (len(logs) / 4000) ** 2
print("\nAll", len(logs), "rows | fast:", round(full_time, 3), "s")
print("Slow method (estimated, not run):", round(estimate / 60, 1), "minutes")
