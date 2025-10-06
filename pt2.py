import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# === Read and clean ===
df = pd.read_excel(
    r'OneDrive_1_10-1-2025\Day 1 Scans\DopFe Peptide Trial 1 Initial 092225.xlsx',
    skiprows=22,
    header=0
)
df = df.apply(pd.to_numeric, errors="coerce")
df = df.dropna(axis=1, how="all")
df = df.dropna(axis=1, thresh=len(df) * 0.1)
df = df.rename(columns={df.columns[0]: "Wavelength"})

# === Adjustable wavelength range ===
focus_min, focus_max = 400, 700
df_range = df[(df["Wavelength"] >= focus_min) & (df["Wavelength"] <= focus_max)]

# === Average replicates ===
sample_groups = {}
for col in df_range.columns[1:]:
    name = col.split('_')[0].split()[0]
    sample_groups.setdefault(name, []).append(col)

avg_df = pd.DataFrame()
avg_df["Wavelength"] = df_range["Wavelength"]

for name, cols in sample_groups.items():
    avg_df[name] = df_range[cols].mean(axis=1)

# === Find max absorbance + wavelength ===
max_data = {}
for sample in avg_df.columns[1:]:
    sub_df = avg_df[(avg_df["Wavelength"] >= focus_min) & (avg_df["Wavelength"] <= focus_max)]
    idx = sub_df[sample].idxmax()
    max_data[sample] = {
        "Max Absorbance": sub_df.loc[idx, sample],
        "Wavelength (nm)": sub_df.loc[idx, "Wavelength"]
    }

max_df = pd.DataFrame(max_data).T

# === Plot ===
plt.figure(figsize=(8, 6))
for sample in avg_df.columns[1:]:
    plt.plot(avg_df["Wavelength"], avg_df[sample], label=sample)
plt.xlim(focus_min, focus_max)
plt.xlabel("Wavelength (nm)")
plt.ylabel("Absorbance (a.u.)")
plt.title(f"Average Absorbance Spectra ({focus_min}-{focus_max} nm)")
plt.legend()
plt.tight_layout()
plot_path = "spectra_plot.png"
plt.savefig(plot_path, dpi=300)
plt.close()

# === Export everything into one Excel file ===
output_file = "Spectra_Analysis_Results.xlsx"
with pd.ExcelWriter(output_file) as writer:
    df.to_excel(writer, index=False, sheet_name="Raw_Data")
    avg_df.to_excel(writer, index=False, sheet_name="Averaged_Spectra")
    max_df.to_excel(writer, sheet_name="Max_Absorbance_Summary")

    # Insert the plot into the workbook
    workbook = writer.book
    worksheet = workbook.add_worksheet("Spectra_Plot")
    worksheet.insert_image("B2", plot_path)

print(f"All data and image saved to '{output_file}'")
