import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

print("--- STEP 1: MACROSCOPIC SCATTER & CORRELATION ---")

# 1. Load Data
# Handle the different column names between your script output and the original all.txt
try:
    df_ds = pd.read_csv("all_DS.txt", sep='\t')
    df_le = pd.read_csv("all_LE.txt", sep='\t')
    
    # all.txt has 'Heavy_Atom_Count' instead of 'HAC'
    df_sile = pd.read_csv("all.txt", sep='\t')
    df_sile.rename(columns={'Heavy_Atom_Count': 'HAC'}, inplace=True)
    
except Exception as e:
    print(f"Error loading files: {e}")

# Add labels
df_ds['Run_Type'] = 'DS Baseline'
df_le['Run_Type'] = 'LE Baseline'
df_sile['Run_Type'] = 'SILE Flagship'

# Filter to just the columns we need to save memory
cols = ['SMILES', 'Docking_Score', 'HAC', 'Run_Type']
df_ds = df_ds[cols]
df_le = df_le[cols]
df_sile = df_sile[cols]

# Combine into one master dataframe
df_master = pd.concat([df_ds, df_le, df_sile], ignore_index=True)
print(f"✅ Combined Data: {len(df_master)} total molecules.\n")

# 2. Calculate Statistics
print("--- REGRESSION STATISTICS ---")
for run_type in ['DS Baseline', 'LE Baseline', 'SILE Flagship']:
    subset = df_master[df_master['Run_Type'] == run_type]
    
    # Calculate Pearson correlation and slope
    slope, intercept, r_value, p_value, std_err = stats.linregress(subset['HAC'], subset['Docking_Score'])
    
    print(f"[{run_type}]")
    print(f"  Count: {len(subset)}")
    print(f"  Mean HAC: {subset['HAC'].mean():.1f} | Mean DS: {subset['Docking_Score'].mean():.2f}")
    print(f"  Slope: {slope:.4f} (Score change per heavy atom)")
    print(f"  R-squared: {r_value**2:.4f}\n")

# 3. Visualization
plt.figure(figsize=(10, 7))

# Create scatter plot with trendlines
sns.lmplot(
    data=df_master, 
    x='HAC', 
    y='Docking_Score', 
    hue='Run_Type',
    palette={'DS Baseline': '#e74c3c', 'LE Baseline': '#3498db', 'SILE Flagship': '#2ecc71'},
    scatter_kws={'alpha': 0.3, 's': 20},
    line_kws={'linewidth': 3},
    height=7, 
    aspect=1.3
)

# Remember: Lower Docking Score is better! 
plt.ylim(0, -14) # Invert Y-axis so "better" is at the top
plt.title("Macroscopic View: Docking Score vs. Heavy Atom Count", fontweight='bold', fontsize=14)
plt.xlabel("Heavy Atom Count (HAC)", fontweight='bold')
plt.ylabel("Docking Score (kcal/mol)", fontweight='bold')
plt.grid(True, linestyle='--', alpha=0.6)
plt.tight_layout()

# Save the plot just in case
plt.savefig("Step1_Scatter_Regression.png", dpi=300)
print("✅ Saved plot as 'Step1_Scatter_Regression.png'")
plt.show()