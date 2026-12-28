
# E-Commerce Log & Session Analyzer

A Python project that reads website logs and finds useful patterns using basic DSA.

## Features
- Flags bot IPs (more than 10 requests in 60 seconds)
- Finds duplicate transaction IDs
- Finds broken journeys (payment without cart or checkout)
- Shows where users drop off
- Counts unique users per page
- Finds longest active-day streaks and peak hours
- Saves a summary to `report.csv`

## DSA Used
| Concept | Used for |
|---|---|
| Hashmap | Grouping rows by user and IP, counting requests per hour |
| Set | Unique users, duplicate transactions, visited pages |
| Sliding window | Bot detection |

## How to Run
Needs Python 3. No extra libraries.

```
python generate_data.py
python analyzer.py
python compare_speed.py
```

## Files
- `generate_data.py`: creates sample logs (`logs.csv`)
- `analyzer.py`: analyzes the logs
- `compare_speed.py`: compares nested loops with a hashmap

## Results (about 100,000 rows)
- Detected all 5 bot IPs, 15 duplicate transactions and 20 broken journeys added to the data
- Hashmap counting: about 0.016 s
- Nested loops: about 6 minutes (estimated from a 4,000-row test)

## Note
The data is randomly generated, with bots and errors added on purpose for testing. Timings vary by computer.
