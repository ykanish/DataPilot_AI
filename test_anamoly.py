
import pandas as pd

from analytics.advanced_analytics import detect_anomalies

df = pd.read_csv("data/SampleSuperstore.csv")

results = detect_anomalies(df, contamination=0.05)

print(results["Anomaly"].value_counts())
print(results[results["Anomaly"] == "Anomaly"].head(10))
