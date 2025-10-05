import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Read file, skipping first 22 rows
df = pd.read_excel(
    r'OneDrive_1_10-1-2025\Day 1 Scans\DopFe Peptide Trial 1 Initial 092225.xlsx',
    skiprows=22,
    header=0
)

# Force numeric conversion
df = df.apply(pd.to_numeric, errors="coerce")

# Drop fully or mostly empty columns
df = df.dropna(axis=1, how="all")
df = df.dropna(axis=1, thresh=len(df) * 0.1)

# Confirm column names
print(df.columns)

# Rename first column to Wavelength if needed
df = df.rename(columns={df.columns[0]: "Wavelength"})

# Filter within wavelength range
focus_min, focus_max = 300, 900
df_range = df[(df["Wavelength"] >= focus_min) & (df["Wavelength"] <= focus_max)]

print(df_range.head())
sample_groups = {}
for col in df_range.columns[1:]:
    name = col.split('_')[0].split()[0]  # basic grouping rule
    sample_groups.setdefault(name, []).append(col)

avg_df = pd.DataFrame()
avg_df["Wavelength"] = df_range["Wavelength"]

for name, cols in sample_groups.items():
    avg_df[name] = df_range[cols].mean(axis=1)

# === Extract max absorbance + wavelength for each averaged sample ===
max_data = {}
for sample in avg_df.columns[1:]:
    sub_df = avg_df.loc[
        (avg_df["Wavelength"] >= focus_min) & (avg_df["Wavelength"] <= focus_max)
    ]
    idx = sub_df[sample].idxmax()
    max_data[sample] = {
        "Max Absorbance": sub_df.loc[idx, sample],
        "Wavelength (nm)": sub_df.loc[idx, "Wavelength"]
    }

max_df = pd.DataFrame(max_data).T
print("Maximum absorbance summary within range:")
print(max_df)

# === Plot average spectra ===
plt.figure(figsize=(8, 6))
for sample in avg_df.columns[1:]:
    plt.plot(avg_df["Wavelength"], avg_df[sample], label=sample)

plt.xlim(focus_min, focus_max)
plt.xlabel("Wavelength (nm)")
plt.ylabel("Absorbance (a.u.)")
plt.title(f"Average Absorbance Spectra ({focus_min}-{focus_max} nm)")
plt.legend()
plt.tight_layout()
plt.show()