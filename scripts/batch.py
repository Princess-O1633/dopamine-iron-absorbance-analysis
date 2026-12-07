import pandas as pd
import matplotlib.pyplot as plt
import glob
import os

# Set folder containing Excel files
folder_path = r'OneDrive_2_10-10-2025\Day 4'
files = glob.glob(os.path.join(folder_path, '*.xlsx'))

# Ask user for wavelength range once
focus_min = int(input("Enter MINIMUM wavelength (nm): ")) # 500
focus_max = int(input("Enter MAXIMUM wavelength (nm): "))

# Loop through all files
for file_path in files:
    filename = os.path.splitext(os.path.basename(file_path))[0]
    
    # Read file
    df = pd.read_excel(file_path, skiprows=22, header=0)
    
    # Convert to numeric, drop empty columns
    df = df.apply(pd.to_numeric, errors="coerce")
    df = df.dropna(axis=1, how="all")
    df = df.dropna(axis=1, thresh=len(df) * 0.1)
    
    # Rename first column to Wavelength if needed
    df = df.rename(columns={df.columns[0]: "Wavelength"})
    
    # Filter wavelength range
    df_range = df[(df["Wavelength"] >= focus_min) & (df["Wavelength"] <= focus_max)]
    
    # Group samples by first character of column name
    sample_groups = {}
    for col in df_range.columns[1:]:
        name = col[0]
        sample_groups.setdefault(name, []).append(col)
    
    # Average replicates
    avg_df = pd.DataFrame()
    avg_df["Wavelength"] = df_range["Wavelength"]
    for name, cols in sample_groups.items():
        avg_df[name] = df_range[cols].mean(axis=1)
    
    # Max absorbance summary
    max_data = {}
    for sample in avg_df.columns[1:]:
        sub_df = avg_df.loc[(avg_df["Wavelength"] >= focus_min) & (avg_df["Wavelength"] <= focus_max)]
        max_val = sub_df[sample].max()
        max_rows = sub_df[sub_df[sample] == max_val]
        max_data[sample] = {
            "Max Absorbance": max_val,
            "Wavelength(s) (nm)": ", ".join(map(str, max_rows["Wavelength"].values))
        }
    max_df = pd.DataFrame(max_data).T
    
    # Plotting
    plt.figure(figsize=(8, 6))
    for sample in avg_df.columns[1:]:
        plt.plot(avg_df["Wavelength"], avg_df[sample], label=sample)
    plt.xlim(focus_min, focus_max)
    plt.xlabel("Wavelength (nm)")
    plt.ylabel("Absorbance (a.u.)")
    plt.title(f"Average Absorbance Spectra ({focus_min}-{focus_max} nm) - {filename}")
    plt.legend(loc='center left', bbox_to_anchor=(1, 0.5))
    plt.tight_layout()
    plt.show()
    
    # Save results
    save_path = os.path.join(folder_path, f"spectra_results_{filename}.xlsx")
    with pd.ExcelWriter(save_path) as writer:
        avg_df.to_excel(writer, sheet_name="Averaged_Spectra", index=False)
        max_df.to_excel(writer, sheet_name="Max_Absorbance_Summary", index=True)

    print(f"Processed {filename}")
