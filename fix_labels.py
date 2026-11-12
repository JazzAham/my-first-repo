import pandas as pd

df = pd.read_csv("dataset_heart.csv")
# map 1→0 (no disease), 2→1 (disease)
df["heart disease"] = df["heart disease"].map({1: 0, 2: 1}).astype(int)
print("Counts after mapping:", df["heart disease"].value_counts(dropna=False).to_dict())
df.to_csv("dataset_heart_clean.csv", index=False)