import pandas as pd
import matplotlib.pyplot as plt

# Read file, skipping first 22 rows
df = pd.read_excel(
    r'OneDrive_1_10-1-2025\Day 1 Scans\DopFe Peptide 3 hour Day 1 092225.xlsx',
    skiprows=22,
    header=0
)
filename = "DopFe Peptide 3 hour Day 1 092225"
# Force string -> numeric
df = df.apply(pd.to_numeric, errors="coerce")

# Drop empty columns
df = df.dropna(axis=1, how="all")
df = df.dropna(axis=1, thresh=len(df) * 0.1)

# Confirm column names
print(f'Columns: {df.columns}')

# Rename first column to Wavelength if needed
df = df.rename(columns={df.columns[0]: "Wavelength"})

# Filter within wavelength range
focus_min = int(input("Enter MINIMUM wavelength (nm): "))
focus_max = int(input("Enter MAXIMIMUM wavelength (nm): "))

df_range = df[(df["Wavelength"] >= focus_min) & (df["Wavelength"] <= focus_max)]

print(f'Filtered data from {focus_min} to {focus_max} nm')
print(df_range.head())


sample_groups = {}
for col in df_range.columns[1:]:
    name = col[0]  # Use the first character of the column name
    sample_groups.setdefault(name, []).append(col)
print(f'Sample groups: {sample_groups}')

avg_df = pd.DataFrame()
avg_df["Wavelength"] = df_range["Wavelength"]

for name, cols in sample_groups.items():
    avg_df[name] = df_range[cols].mean(axis=1)

print("Averaged DataFrame:")
print(avg_df)

max_data = {}
for sample in avg_df.columns[1:]:
    sub_df = avg_df.loc[
        (avg_df["Wavelength"] >= focus_min) & (avg_df["Wavelength"] <= focus_max)
    ]
    # Find all wavelengths that share the same maximum absorbance
    max_val = sub_df[sample].max()
    max_rows = sub_df[sub_df[sample] == max_val]
    max_data[sample] = {
    "Max Absorbance": max_val,
    "Wavelength(s) (nm)": ", ".join(map(str, max_rows["Wavelength"].values))
}

max_df = pd.DataFrame(max_data).T
print("Maximum absorbance summary within range:")
print(max_df)

# Plotting
plt.figure(figsize=(8, 6))
for sample in avg_df.columns[1:]:
    plt.plot(avg_df["Wavelength"], avg_df[sample], label=sample)

plt.xlim(focus_min, focus_max)
plt.xlabel("Wavelength (nm)")
plt.ylabel("Absorbance (a.u.)")
plt.title(f"Average Absorbance Spectra ({focus_min}-{focus_max} nm)")
plt.legend(loc='center left', bbox_to_anchor=(1, 0.5))
plt.tight_layout()
plt.show()


# Save results
with pd.ExcelWriter(f"spectra_results 400-800 {filename}.xlsx") as writer:
    avg_df.to_excel(writer, sheet_name=f"Averaged_Spectra", index=False)
    max_df.to_excel(writer, sheet_name="Max_Absorbance_Summary", index=True)