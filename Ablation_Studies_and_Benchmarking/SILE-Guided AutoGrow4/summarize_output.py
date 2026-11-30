import os
import glob
import pandas as pd
from rdkit import Chem
from tqdm import tqdm

print("--- STARTING SBDD DATA CONSOLIDATION ---")

# Universal relative path (current directory)
base_path = "."

# We select 3 runs for DS and 3 runs for LE
ds_runs = ["Run_0", "Run_1", "Run_3"]
le_runs = ["Run_4", "Run_5", "Run_6"]

def consolidate_runs(run_list, output_filename, is_le=False):
    master_data = {} # Dictionary to ensure unique SMILES
    
    for run in run_list:
        run_path = os.path.join(base_path, run)
        # Find all .smi files recursively in this run (Linux/Universal)
        smi_files = glob.glob(os.path.join(run_path, "**", "*.smi"), recursive=True)
        
        for file in smi_files:
            # We only want the ranked generation files, not intermediate temp files
            if "ranked" not in file:
                continue
                
            try:
                # AutoGrow4 output is tab-separated
                df = pd.read_csv(file, sep='\t', header=None, on_bad_lines='skip')
                
                # Iterate through rows
                for idx, row in df.iterrows():
                    smiles = str(row[0])
                    # Ensure it's a valid string
                    if pd.isna(smiles) or len(smiles) < 5:
                        continue
                        
                    # Extract Docking Score (Column 5, which is index 4)
                    try:
                        docking_score = float(row[4])
                    except:
                        continue
                        
                    # Extract LE if it's the LE run (Column 6, index 5)
                    le_score = None
                    if is_le:
                        try:
                            le_score = float(row[5])
                        except:
                            pass

                    # Canonicalize to prevent duplicates across generations
                    mol = Chem.MolFromSmiles(smiles)
                    if mol:
                        canon_smi = Chem.MolToSmiles(mol)
                        hac = mol.GetNumHeavyAtoms()
                        
                        # Only keep the best docking score if we see the same molecule twice
                        if canon_smi not in master_data or docking_score < master_data[canon_smi]['Docking_Score']:
                            master_data[canon_smi] = {
                                'SMILES': canon_smi,
                                'Docking_Score': docking_score,
                                'HAC': hac,
                                'Origin_Run': run
                            }
                            if is_le:
                                master_data[canon_smi]['LE_Score'] = le_score
            except Exception as e:
                # Silent pass on unreadable lines to prevent script crashing
                pass

    # Convert to DataFrame and Save as tab-separated .txt
    df_out = pd.DataFrame(list(master_data.values()))
    out_path = os.path.join(base_path, output_filename)
    df_out.to_csv(out_path, sep='\t', index=False)
    
    print(f"✅ Saved {output_filename}: {len(df_out)} unique molecules.")
    return df_out

# Run the consolidation
df_ds = consolidate_runs(ds_runs, "all_DS.txt", is_le=False)
df_le = consolidate_runs(le_runs, "all_LE.txt", is_le=True)

print("\n--- QUICK SUMMARY ---")
print(f"DS Baseline: {len(df_ds)} molecules. Avg DS: {df_ds['Docking_Score'].mean():.2f}")
print(f"LE Baseline: {len(df_le)} molecules. Avg DS: {df_le['Docking_Score'].mean():.2f}")