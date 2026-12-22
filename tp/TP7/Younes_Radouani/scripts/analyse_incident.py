"""Analyse horaire reproductible du journal remis avec la séance 9."""
from pathlib import Path

import pandas as pd

from maintai.config import FEATURES

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    df = pd.read_json(root / "S9_exercices_fichiers/incident.jsonl", lines=True)
    df["time"] = pd.to_datetime(df["time"], utc=True)
    hourly = df.resample("1h", on="time")[FEATURES + ["alert"]].mean()
    hourly = hourly.rename(columns={"alert": "part_alertes"})
    hourly["effectif"] = df.resample("1h", on="time").size()
    dest = root / "resultats"
    dest.mkdir(exist_ok=True)
    hourly.round(4).to_csv(dest / "incident_par_heure.csv")
    print(hourly.round(2).to_string())
