import pandas as pd
import os

def load_data(path):
    if not os.path.exists(path):
        return None

    df = pd.read_csv(path)
    df = df.sort_values("Timestamp")

    for col in ["Latitude", "Longitude", "Speed", "Fuel"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    return df.dropna()