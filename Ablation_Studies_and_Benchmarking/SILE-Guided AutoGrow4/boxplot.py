import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

print("--- STEP 2: BINNED EFFICIENCY BOXPLOT ---")

# 1. Load Data
try:
    df_ds = pd.read_csv("all_DS.txt", sep='\t')
    df_sile = pd.read_csv("all.txt", sep='\t')
    df_sile.rename(columns={'Heavy_Atom_Count': 'HAC'}, inplace=True)
except Exception as e:
    print(f"Error loading files: {e}")

df_ds['Run_Type'] = 'DS Baseline'
df_sile['Run_Type'] = 'SILE Flagship'

# Combine and filter (We ignore LE for this plot as it dominates low-affinity space)
df = pd.concat([df_ds[['Docking_Score', 'HAC', 'Run_Type']], 
                df_sile[['Docking_Score', 'HAC', 'Run_Type']]]).reset_index(drop=True)

# Drop anything with Docking Score > -8.0 (we only care about the viable ligands)
df = df[df['Docking_Score'] <= -8.0].copy()

# 2. Create the Bins
bins = [-100, -12.0, -11.5, -11.0, -10.5, -10.0, -9.5, -9.0, -8.5, -8.0]
labels = [
    '< -12.0', 
    '[-12.0, -11.5)', 
    '[-11.5, -11.0)', 
    '[-11.0, -10.5)', 
    '[-10.5, -10.0)', 
    '[-10.0, -9.5)', 
    '[-9.5, -9.0)', 
    '[-9.0, -8.5)', 
    '[-8.5, -8.0)'
]

df['DS_Bin'] = pd.cut(df['Docking_Score'], bins=bins, labels=labels, right=False)

# 3. Generate Detailed Text Report
txt_out = "Step2_Boxplot_Analysis.txt"
with open(txt_out, 'w') as f:
    f.write("=== SBDD ABLATION: BINNED EFFICIENCY ANALYSIS ===\n")
    f.write("Question: At equivalent binding affinities, which algorithm uses fewer heavy atoms?\n\n")
    
    # Calculate stats for each bin
    for bin_label in labels:
        f.write(f"--- DOCKING SCORE INTERVAL: {bin_label} ---\n")
        
        ds_subset = df[(df['DS_Bin'] == bin_label) & (df['Run_Type'] == 'DS Baseline')]
        sile_subset = df[(df['DS_Bin'] == bin_label) & (df['Run_Type'] == 'SILE Flagship')]
        
        if len(ds_subset) > 0:
            f.write(f"  DS Baseline   -> Count: {len(ds_subset):<4} | Mean HAC: {ds_subset['HAC'].mean():.2f} (±{ds_subset['HAC'].std():.2f})\n")
        else:
            f.write("  DS Baseline   -> No molecules in this interval.\n")
            
        if len(sile_subset) > 0:
            f.write(f"  SILE Flagship -> Count: {len(sile_subset):<4} | Mean HAC: {sile_subset['HAC'].mean():.2f} (±{sile_subset['HAC'].std():.2f})\n")
        else:
            f.write("  SILE Flagship -> No molecules in this interval.\n")
            
        # Quick comparative insight
        if len(ds_subset) > 0 and len(sile_subset) > 0:
            diff = ds_subset['HAC'].mean() - sile_subset['HAC'].mean()
            if diff > 0:
                f.write(f"  Result: SILE achieved this affinity using {diff:.2f} FEWER heavy atoms on average.\n")
            else:
                f.write(f"  Result: DS Baseline achieved this affinity using {abs(diff):.2f} FEWER heavy atoms on average.\n")
        f.write("\n")

print(f"✅ Detailed analysis written to {txt_out}")

# 4. Generate the Visualization
plt.figure(figsize=(14, 7))

sns.boxplot(
    data=df, 
    x='DS_Bin', 
    y='HAC', 
    hue='Run_Type',
    palette={'DS Baseline': '#e74c3c', 'SILE Flagship': '#2ecc71'},
    showmeans=True,
    meanprops={"marker":"o", "markerfacecolor":"white", "markeredgecolor":"black", "markersize":"5"}
)

plt.title("Generative Efficiency: Heavy Atom Count vs. Target Binding Affinity", fontweight='bold', fontsize=15)
plt.xlabel("Docking Score Interval (kcal/mol)", fontweight='bold', fontsize=12)
plt.ylabel("Heavy Atom Count (HAC)", fontweight='bold', fontsize=12)
plt.xticks(rotation=45)
plt.legend(title="Generative Policy")
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.tight_layout()

plt.savefig("Step2_Binned_Boxplot.png", dpi=300)
print("✅ Saved plot as 'Step2_Binned_Boxplot.png'")
plt.show()