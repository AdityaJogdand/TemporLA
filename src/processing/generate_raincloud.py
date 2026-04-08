# generate_raincloud.py

import pandas as pd

# =========================
# CONFIG
# =========================

INPUT_CSV  = "data/raw/df_temporLA_testing_hi_lo.csv"
OUTPUT_MD  = "raincloud.md"

# Actions to exclude (system/meta events)
EXCLUDE_ACTIONS = ["START", "END", "OFF_TASK", "CHATGPT_SCAFFOLD"]


# =========================
# LOAD & CLEAN
# =========================

df = pd.read_csv(INPUT_CSV, low_memory=False)

# Convert milliseconds elapsed → minute bin
df["minute_bin"] = (df["till_starttime_milliseconds"] / 60000).astype(int)

# Filter out non-behavioral actions
df = df[~df["action_label"].isin(EXCLUDE_ACTIONS)]

print(f"✅ Loaded {len(df)} rows")
print(f"   Groups  : {sorted(df['Group'].unique().tolist())}")
print(f"   Actions : {sorted(df['action_label'].unique().tolist())}")
print(f"   Minutes : {df['minute_bin'].min()} → {df['minute_bin'].max()}")


# =========================
# AGGREGATE
# =========================

# Overall (all groups combined)
overall = (
    df.groupby(["minute_bin", "action_label"])
    .size()
    .reset_index(name="count")
    .assign(group="ALL")
)

# Per group (A, B, C)
per_group = (
    df.groupby(["minute_bin", "action_label", "Group"])
    .size()
    .reset_index(name="count")
    .rename(columns={"Group": "group"})
)

# Combine both
rc = pd.concat([overall, per_group], ignore_index=True)
rc = rc.sort_values(["group", "minute_bin", "action_label"]).reset_index(drop=True)

print(f"\n📊 Aggregated rows: {len(rc)}")
print(f"   Groups in output: {sorted(rc['group'].unique().tolist())}")


# =========================
# WRITE MARKDOWN TABLE
# =========================

lines = []
lines.append("| minute_bin | action_label      | group |   count |")
lines.append("|-------------:|:------------------|:------|--------:|")

for _, row in rc.iterrows():
    lines.append(
        f"| {int(row['minute_bin']):>12} "
        f"| {str(row['action_label']):<17} "
        f"| {str(row['group']):<5} "
        f"| {int(row['count']):>7} |"
    )

with open(OUTPUT_MD, "w") as f:
    f.write("\n".join(lines))

print(f"\n✅ raincloud.md saved to {OUTPUT_MD}")
print(f"   Total rows: {len(rc)}")