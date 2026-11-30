import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

print("--- STEP 3: HAC-BINNED AFFINITY ANALYSIS ---")

# 1. Load Data
try:
    df_ds = pd.read_csv("all_DS.txt", sep='\t')
    df_sile = pd.read_csv("all.txt", sep='\t')
    df_sile.rename(columns={'Heavy_Atom_Count': 'HAC'}, inplace=True)
except Exception as e:
    print(f"Error loading files: {e}")

df_ds['Run_Type'] = 'DS Baseline'
df_sile['Run_Type'] = 'SILE Flagship'

# Combine Data
df = pd.concat([df_ds[['Docking_Score', 'HAC', 'Run_Type']], 
                df_sile[['Docking_Score', 'HAC', 'Run_Type']]], ignore_index=True)

# 2. Create the HAC Bins
bins = [0, 15, 20, 25, 30, 35, 40, 100]
labels = [
    '< 15', 
    '[15 - 20)', 
    '[20 - 25)', 
    '[25 - 30)', 
    '[30 - 35)', 
    '[35 - 40)', 
    '> 40'
]

df['HAC_Bin'] = pd.cut(df['HAC'], bins=bins, labels=labels, right=False)

# 3. Generate Detailed Text Report
txt_out = "Step3_HAC_Binned_Analysis.txt"
with open(txt_out, 'w') as f:
    f.write("=== SBDD ABLATION: HAC-BINNED AFFINITY ANALYSIS ===\n")
    f.write("Question: For a given molecular size, which algorithm discovers better binders?\n\n")
    
    for bin_label in labels:
        f.write(f"--- HEAVY ATOM COUNT: {bin_label} ---\n")
        
        ds_subset = df[(df['HAC_Bin'] == bin_label) & (df['Run_Type'] == 'DS Baseline')]
        sile_subset = df[(df['HAC_Bin'] == bin_label) & (df['Run_Type'] == 'SILE Flagship')]
        
        ds_mean = ds_subset['Docking_Score'].mean() if len(ds_subset) > 0 else np.nan
        sile_mean = sile_subset['Docking_Score'].mean() if len(sile_subset) > 0 else np.nan
        
        f.write(f"  DS Baseline   -> Count: {len(ds_subset):<4} | Mean Score: {ds_mean:.3f} (±{ds_subset['Docking_Score'].std():.3f})\n")
        f.write(f"  SILE Flagship -> Count: {len(sile_subset):<4} | Mean Score: {sile_mean:.3f} (±{sile_subset['Docking_Score'].std():.3f})\n")
        
        if len(ds_subset) > 0 and len(sile_subset) > 0:
            diff = sile_mean - ds_mean
            if diff < 0: # More negative is better
                f.write(f"  Result: SILE is BETTER by {abs(diff):.3f} kcal/mol on average.\n")
            elif diff > 0:
                f.write(f"  Result: DS is BETTER by {abs(diff):.3f} kcal/mol on average.\n")
        f.write("\n")

print(f"✅ Detailed analysis written to {txt_out}")

# 4. Generate the Visualization
plt.figure(figsize=(14, 7))

sns.boxplot(
    data=df, 
    x='HAC_Bin', 
    y='Docking_Score', 
    hue='Run_Type',
    palette={'DS Baseline': '#e74c3c', 'SILE Flagship': '#2ecc71'},
    showmeans=True,
    meanprops={"marker":"o", "markerfacecolor":"white", "markeredgecolor":"black", "markersize":"5"}
)

plt.title("Intrinsic Efficiency: Binding Affinity vs. Permitted Molecular Size", fontweight='bold', fontsize=15)
plt.xlabel("Heavy Atom Count (HAC) Interval", fontweight='bold', fontsize=12)
plt.ylabel("Docking Score (kcal/mol)", fontweight='bold', fontsize=12)

# Invert Y-axis so better scores (more negative) are at the top
plt.ylim(0, -14) 
plt.legend(title="Generative Policy")
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.tight_layout()

plt.savefig("Step3_HAC_Binned_Boxplot.png", dpi=300)
print("✅ Saved plot as 'Step3_HAC_Binned_Boxplot.png'")
plt.show()