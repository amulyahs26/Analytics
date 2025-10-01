import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pymongo import MongoClient
from sklearn.ensemble import RandomForestClassifier
import time

mongo_client = MongoClient("mongodb://localhost:27017/")
db = mongo_client["factory"]
collection = db["sensor_data"]


def load_data():
    data = list(collection.find())
    if not data:
        return pd.DataFrame()
    df = pd.DataFrame(data)

    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True).dt.tz_convert(None)
        df = df.sort_values("timestamp")

    return df

train = pd.DataFrame({
    "vibration": np.linspace(0.1, 1.6, 30),
    "temperature": 25 + np.linspace(0, 5, 30)
})
train["failure"] = (train["vibration"] > 1.2).astype(int)

X_train = train[["vibration", "temperature"]]
y_train = train["failure"]

model = RandomForestClassifier(n_estimators=50, random_state=42)
model.fit(X_train, y_train)

plt.ion()
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

while True:
    df = load_data()
    if df.empty:
        print("No sensor data available yet, working for device...")
    else:
        if {"vibration", "temperature"}.issubset(df.columns):
            df["prediction"] = model.predict(df[["vibration", "temperature"]])

            latest = df.iloc[-1]
            print("\n Latest Reading:", latest.to_dict())

            if latest["prediction"] == 1:
                print(f" Failure risk detected at {latest['timestamp']}")
            else:
                print(f"Normal operation at {latest['timestamp']}")
            
            ax1.clear()
            ax2.clear()

            ax1.plot(df["timestamp"], df["vibration"], marker="o", label="Vibration")
            ax1.plot(df["timestamp"], df["temperature"], marker="x", label="Temperature")
            ax1.set_title("Sensor Trends")
            ax1.set_xlabel("Timestamp")
            ax1.set_ylabel("Value")
            ax1.legend()
            ax1.grid(True)

            #failure prediction
            ax2.bar(df["timestamp"], df["prediction"], color="orange")
            ax2.set_title("Failure Predictions")
            ax2.set_xlabel("Timestamp")
            ax2.set_ylabel("Prediction (0=Normal, 1=Failure)")
            ax2.grid(True)

            plt.tight_layout()
            plt.draw()
            plt.pause(0.1)
        else:
            print("Data missing 'vibration' or 'temperature' fields")
    time.sleep(5)
