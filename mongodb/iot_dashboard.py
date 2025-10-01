import time
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from azure.digitaltwins.core import DigitalTwinsClient
from azure.identity import DefaultAzureCredential

# ---- Azure ADT Connection ----
ADT_URL = "https://digitaltwinamulya01.api.eus.digitaltwins.azure.net"
credential = DefaultAzureCredential()
client = DigitalTwinsClient(ADT_URL, credential)

# ---- List of Twin IDs ----
TWIN_IDS = [
    "RefineryUnit01",
    "RetailStation01",
    "DrillingRig01",
    "Wellhead01",
    "PipelineSegment01",
    "CompressorStation01",
    "GasTurbine01",
    "Transformer01"
]

# ---- Threshold rules for each twin (example) ----
THRESHOLDS = {
    "RefineryUnit01": {"temperature": (150, 300), "pressure": (20, 50)},
    "RetailStation01": {"sales": (50, 500)},
    "DrillingRig01": {"pressure": (200, 500)},
    "Wellhead01": {"pressure": (100, 400)},
    "PipelineSegment01": {"pressure": (80, 300)},
    "CompressorStation01": {"energyConsumption": (200, 1000)},
    "GasTurbine01": {"pressure": (50, 150)},
    "Transformer01": {"voltage": (110, 400)}
}

# ---- Function to fetch twin data ----
def fetch_twin_data(twin_id):
    try:
        twin = client.get_digital_twin(twin_id)
        return twin
    except Exception as e:
        st.error(f"Error fetching twin {twin_id}: {e}")
        return None

# ---- Evaluate health ----
def evaluate_health(twin_id, twin):
    if twin_id not in THRESHOLDS:
        return True
    rules = THRESHOLDS[twin_id]
    for prop, (low, high) in rules.items():
        if prop in twin and isinstance(twin[prop], dict) and "value" in twin[prop]:
            value = twin[prop]["value"]
            if not (low <= value <= high):
                return False
    return True

# ---- Make a Plotly gauge ----
def make_gauge(value, low, high, title, unit=""):
    # Compute ranges for gauge coloring
    mid = (low + high) / 2
    return go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=value,
            title={"text": f"{title} {unit}"},
            gauge={
                "axis": {"range": [low * 0.8, high * 1.2]},
                "bar": {"color": "darkblue"},
                "steps": [
                    {"range": [low * 0.8, low], "color": "lightgray"},
                    {"range": [low, high], "color": "lightgreen"},
                    {"range": [high, high * 1.2], "color": "red"},
                ],
            },
        )
    )

# ---- Streamlit page ----
st.set_page_config(page_title="Digital Twin Dashboard", layout="wide")
st.title("🏭 Digital Twin Dashboard with Gauges")
st.markdown("Real-time monitoring of all twins. Auto-refreshes every 10 seconds.")

# ---- Main Loop ----
placeholder = st.empty()

while True:
    with placeholder.container():
        for twin_id in TWIN_IDS:
            twin = fetch_twin_data(twin_id)
            if not twin:
                continue
            healthy = evaluate_health(twin_id, twin)

            st.markdown(f"### 🔹 {twin_id}")
            st.write("Status:", "✅ HEALTHY" if healthy else "❌ UNHEALTHY")

            # Collect numeric props
            data_dict = {}
            for k, v in twin.items():
                if isinstance(v, dict) and "value" in v:
                    data_dict[k] = v["value"]
                elif isinstance(v, (int, float)):
                    data_dict[k] = v

            # Show table of props
            if data_dict:
                df = pd.DataFrame(data_dict.items(), columns=["Property", "Value"])
                st.dataframe(df, use_container_width=True, height=200)

            # Show gauges for properties with thresholds
            if twin_id in THRESHOLDS:
                cols = st.columns(len(THRESHOLDS[twin_id]))
                idx = 0
                for prop, (low, high) in THRESHOLDS[twin_id].items():
                    if prop in twin and isinstance(twin[prop], dict):
                        val = twin[prop]["value"]
                        fig = make_gauge(val, low, high, prop)
                        cols[idx].plotly_chart(fig, use_container_width=True)
                        idx += 1

            st.markdown("---")
    time.sleep(10)
