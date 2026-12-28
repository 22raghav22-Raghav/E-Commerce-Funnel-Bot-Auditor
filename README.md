# E-Commerce Log & Session Analyzer

Finds bot traffic, duplicate transactions, broken journeys, drop-off pages,
active day streaks and peak hours in website logs. Python only, no libraries to install.

## How to run
    python generate_data.py
    python analyzer.py
    python compare_speed.py

## DSA used
- Hashmap: group rows by user and IP, count requests per hour
- Set: unique users, duplicate transaction IDs, visited pages, active days
- Sliding window: more than 10 requests in 60 seconds

The data is randomly generated, with bots and errors added on purpose.
