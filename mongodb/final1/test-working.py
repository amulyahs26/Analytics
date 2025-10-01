import streamlit as st
import pandas as pd
import numpy as np
from pymongo import MongoClient
from sklearn.ensemble import RandomForestClassifier

mongo_client = MongoClient("mongodb://localhost:27017/")
db = mongo_client["factory"]
collection = db["sensor_data"]


def load_data():
    data = list(collection.find())
    if not data:
        return pd.DataFrame()
    df = pd.DataFrame(data)


    if "timestamp" not in df.columns:
        df["timestamp"] = df["_id"].apply(lambda x: x.generation_time)

    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce", utc=True)
    df = df.dropna(subset=["timestamp"])
    df["timestamp"] = df["timestamp"].dt.tz_convert(None)

    return df.sort_values("timestamp")

train = pd.DataFrame({
    "vibration": np.linspace(0.1, 1.6, 30),
    "temperature": 25 + np.linspace(0, 5, 30)
})
train["failure"] = (train["vibration"] > 1.2).astype(int)

X_train = train[["vibration", "temperature"]]
y_train = train["failure"]

model = RandomForestClassifier(n_estimators=50, random_state=42)
model.fit(X_train, y_train)


st.set_page_config(page_title = "Iot Factory Dashboard", layout="wide")
st.title("Industry 4.0 Dashboard (MongoDB + ML)")

from streamlit_autorefresh import st_autorefresh
st_autorefresh(interval=10 * 1000, limit=None, key="refresh")

df = load_data()

if df.empty:
    st.warning("No data in MonogoDB yet. waiting for IoT Hub messagess...")
    st.stop()

if {"vibration", "temperature"}.issubset(df.columns):
    df["prediction"] = model.predict(df[["vibration", "temperature"]])
else:
    st.error("MongoDB data is missing 'vibration' or 'temperature' fields")
    st.stop()

latest = df.iloc[-1]
if latest["prediction"] == 1:
    st.error(f"{latest['timestamp']} | FAILURE RISK!! Vib={latest['vibration']} Temp={latest['temperature']}")
else:
    st.success(f"{latest['timestamp']} | Normal Operation!! Vib={latest['vibration']} Temp={latest['temperature']}")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Sensor Data Trends")
    st.line_chart(df.set_index("timestamp")[["vibration", "temperature"]])

with col2:
    st.subheader("Failure Prediction")
    st.bar_chart(df.set_index("timestamp")[["prediction"]])
