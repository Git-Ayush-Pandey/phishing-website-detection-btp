import pandas as pd
import glob

# 📁 path to your folder (change if needed)
folder_path = "./"   # current folder

import re

files = glob.glob(folder_path + "features_part_*.csv")

# 🔥 sort properly by number
files = sorted(files, key=lambda x: int(re.search(r'(\d+)', x).group()))

print("Files found:", files)

all_dfs = []

for file in files:
    print(f"Reading {file} ...")
    
    df = pd.read_csv(file)
    all_dfs.append(df)

# 🔗 merge all
final_df = pd.concat(all_dfs, ignore_index=True)

# 🔥 IMPORTANT: fill missing values
final_df.fillna(-1, inplace=True)

# 💾 save merged file
output_file = "final_merged_features.csv"
final_df.to_csv(output_file, index=False)

print("\n Done! Merged file saved as:", output_file)
print("Total rows:", len(final_df))
print("Total columns:", len(final_df.columns))