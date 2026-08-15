"""
Generates a synthetic User Behavior Analytics dataset for training/demo.
Replace with real historical login_activity data in production.
Run with: python -m ai.generate_dataset
"""
import numpy as np
import pandas as pd

np.random.seed(42)

N = 6000
browsers = ["Chrome", "Firefox", "Edge", "Safari", "Opera"]
os_list = ["Windows", "macOS", "Linux", "Android", "iOS"]
devices = ["Desktop", "Mobile", "Tablet"]
locations = ["Chennai", "Bangalore", "Mumbai", "Delhi", "Unknown_Foreign"]

rows = []
for i in range(N):
    is_attack = np.random.rand() < 0.22

    if not is_attack:
        login_hour = np.random.choice(range(8, 20))
        failed_attempts = np.random.choice([0, 0, 0, 1], p=[0.7, 0.15, 0.1, 0.05])
        session_duration = np.random.normal(1800, 400)
        request_frequency = np.random.normal(20, 5)
        location = np.random.choice(locations[:4], p=[0.4, 0.3, 0.2, 0.1])
        browser = np.random.choice(browsers, p=[0.5, 0.2, 0.15, 0.1, 0.05])
        device = np.random.choice(devices, p=[0.7, 0.25, 0.05])
    else:
        login_hour = np.random.choice(list(range(0, 6)) + list(range(21, 24)))
        failed_attempts = np.random.choice([2, 3, 4, 5, 6])
        session_duration = np.random.choice([np.random.normal(60, 20), np.random.normal(6000, 1000)])
        request_frequency = np.random.normal(80, 20)
        location = np.random.choice(locations, p=[0.15, 0.15, 0.15, 0.15, 0.4])
        browser = np.random.choice(browsers)
        device = np.random.choice(devices)

    rows.append({
        "ip_address": f"192.168.{np.random.randint(0,255)}.{np.random.randint(0,255)}",
        "browser": browser,
        "os": np.random.choice(os_list),
        "device": device,
        "location": location,
        "login_hour": int(login_hour),
        "day_of_week": int(np.random.randint(0, 7)),
        "session_duration": max(5, int(session_duration)),
        "request_frequency": max(1, int(request_frequency)),
        "failed_attempts_before": int(failed_attempts),
        "is_threat": int(is_attack),
    })

df = pd.DataFrame(rows)
df.to_csv("ai/dataset.csv", index=False)
print(f"Generated {len(df)} rows -> ai/dataset.csv")
print(df["is_threat"].value_counts())
