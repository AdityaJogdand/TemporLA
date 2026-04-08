# src/processing/aggregate.py

import json
import os
import re
import pandas as pd


# =========================
# MARKDOWN TABLE PARSER
# =========================

def parse_markdown_table(path: str) -> pd.DataFrame:
    """
    Parses a markdown pipe-table into a pandas DataFrame.
    Handles leading/trailing pipes and alignment rows (e.g. |:---|---:|).
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"❌ Missing file: {path}")

    rows = []
    headers = None

    with open(path, "r") as f:
        for line in f:
            line = line.strip()

            if not line:
                continue

            # Skip alignment rows like |:---|:---:|---:|
            if re.match(r"^\|[\s:\-|]+\|$", line):
                continue

            if not line.startswith("|"):
                continue

            cells = [c.strip() for c in line.split("|")]
            cells = [c for c in cells if c != ""]

            if headers is None:
                headers = cells
            else:
                rows.append(cells)

    if not headers or not rows:
        raise ValueError(f"❌ Could not parse table from {path}")

    df = pd.DataFrame(rows, columns=headers)

    # Auto-convert numeric columns
    for col in df.columns:
        try:
            df[col] = pd.to_numeric(df[col])
        except (ValueError, TypeError):
            pass

    return df


# =========================
# LOAD JSON
# =========================

def load_json(path: str):
    if not os.path.exists(path):
        raise FileNotFoundError(f"❌ Missing file: {path}")
    with open(path, "r") as f:
        return json.load(f)


# =========================
# PARSE ENA.MD
# Columns: from_code, to_code, weight
# Output: dict of "FROM<->TO": weight
# =========================

def parse_ena(path: str) -> dict:
    df = parse_markdown_table(path)

    ena = {}
    for _, row in df.iterrows():
        key = f"{row['from_code']}<->{row['to_code']}"
        ena[key] = round(float(row["weight"]), 4)

    return ena


# =========================
# PARSE TNA.MD (Transition Network Analysis)
# Columns: from_action, to_action, probability
# Output: dict of "FROM->TO": probability
# =========================

def parse_tna(path: str) -> dict:
    df = parse_markdown_table(path)

    transitions = {}
    for _, row in df.iterrows():
        key = f"{row['from_action']}->{row['to_action']}"
        transitions[key] = round(float(row["probability"]), 4)

    return transitions


# =========================
# PARSE RAINCLOUD.MD
# Columns: minute_bin, action_label, [group], count
#
# Supports two formats:
#   - Without group: minute_bin | action_label | count
#   - With group:    minute_bin | action_label | group | count
#
# Output:
#   temporal: { minute_bin: { action: count } }  — uses ALL group if present
#   raw_rows: expanded rows for story summary timeline
# =========================

def parse_raincloud(path: str) -> tuple[dict, list]:
    """
    Returns:
        temporal: dict with per-minute-bin action counts (overall / ALL group)
        raw_rows: list of individual row dicts for story summary timeline
    """
    df = parse_markdown_table(path)

    has_group = "group" in df.columns

    # Build temporal summary: overall and per-group
    # {
    #   "overall": { "0": { "INSTRUCTION": 297, ... } },
    #   "by_group": { "A": { "0": { "ESSAY": 34, ... } } }
    # }
    temporal = {"overall": {}, "by_group": {}}
    for _, row in df.iterrows():
        bin_key = str(int(row["minute_bin"]))
        action  = str(row["action_label"])
        count   = int(row["count"])
        group   = str(row["group"]) if has_group else "ALL"

        # Update by_group
        if has_group and group != "ALL":
            if group not in temporal["by_group"]:
                temporal["by_group"][group] = {}
            if bin_key not in temporal["by_group"][group]:
                temporal["by_group"][group][bin_key] = {}
            temporal["by_group"][group][bin_key][action] = count

        # Update overall
        if (has_group and group == "ALL") or (not has_group):
            if bin_key not in temporal["overall"]:
                temporal["overall"][bin_key] = {}
            temporal["overall"][bin_key][action] = count

    # Build raw_rows — expand each (minute_bin, action, group, count) row
    # into `count` individual rows so build_compact_timeline can aggregate them
    raw_rows = []
    for _, row in df.iterrows():
        minute_bin = int(row["minute_bin"])
        action     = str(row["action_label"])
        count      = int(row["count"])
        group      = str(row["group"]) if has_group else "ALL"

        for _ in range(count):
            raw_rows.append({
                "timestamp": minute_bin,
                "action":    action,
                "group":     group
            })

    print(f"   Groups found in raincloud: "
          f"{sorted(df['group'].unique().tolist()) if has_group else ['ALL']}")

    return temporal, raw_rows


# =========================
# AGGREGATION
# =========================

def build_combined_json(
    raincloud_path   = "raincloud.md",
    tna_path         = "tna.md",
    ena_path         = "ena.md",
    # Legacy JSON paths — used as fallback if markdown files not found
    temporal_path    = "data/processed/temporal.json",
    transitions_path = "data/processed/transitions.json",
    ena_json_path    = "data/processed/ena.json",
    ena_groups_path  = "data/processed/ena_groups.json",
    raw_csv_path     = "data/raw/sample_events.csv"
) -> dict:
    """
    Builds combined.json from markdown sources (raincloud.md, tna.md, ena.md).
    Falls back to legacy JSON files if markdown files are not found.
    """

    combined = {}

    # ── ENA ──────────────────────────────────────────────────────────
    if os.path.exists(ena_path):
        print(f"📖 Parsing ENA from {ena_path}")
        combined["ena_overall"] = parse_ena(ena_path)
        combined["ena"]         = combined["ena_overall"]
    elif os.path.exists(ena_json_path):
        print(f"📖 Loading ENA from {ena_json_path}")
        combined["ena_overall"] = load_json(ena_json_path)
        combined["ena"]         = combined["ena_overall"]
    else:
        print("⚠️  No ENA source found.")

    if os.path.exists(ena_groups_path):
        combined["ena_groups"] = load_json(ena_groups_path)

    # ── TRANSITIONS (TNA) ────────────────────────────────────────────
    if os.path.exists(tna_path):
        print(f"📖 Parsing TNA (transitions) from {tna_path}")
        combined["transitions"] = parse_tna(tna_path)
    elif os.path.exists(transitions_path):
        print(f"📖 Loading transitions from {transitions_path}")
        combined["transitions"] = load_json(transitions_path)
    else:
        print("⚠️  No transitions source found.")

    # ── TEMPORAL + RAW ROWS (RAINCLOUD) ──────────────────────────────
    if os.path.exists(raincloud_path):
        print(f"📖 Parsing Raincloud from {raincloud_path}")
        temporal, raw_rows = parse_raincloud(raincloud_path)
        combined["temporal"]  = temporal
        combined["raw_rows"]  = raw_rows
    elif os.path.exists(temporal_path):
        print(f"📖 Loading temporal from {temporal_path}")
        combined["temporal"] = load_json(temporal_path)
        if os.path.exists(raw_csv_path):
            df = pd.read_csv(raw_csv_path)
            combined["raw_rows"] = df.to_dict(orient="records")
        else:
            print("⚠️  No raw rows source found. Story summary will be disabled.")
    else:
        print("⚠️  No temporal source found.")

    return combined


# =========================
# SAVE
# =========================

def save_combined(data: dict, path="data/processed/combined.json"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=4)
    print(f"✅ Combined JSON saved to {path}")


# =========================
# MAIN
# =========================

if __name__ == "__main__":
    print("📦 Building combined analytics JSON...\n")

    combined = build_combined_json()

    print("\n📊 Parsed sections:")
    for key, val in combined.items():
        if isinstance(val, dict):
            print(f"   {key}: {len(val)} entries")
        elif isinstance(val, list):
            # Show group breakdown for raw_rows
            if key == "raw_rows":
                import collections
                groups = collections.Counter(r["group"] for r in val)
                print(f"   {key}: {len(val)} rows — groups: {dict(groups)}")
            else:
                print(f"   {key}: {len(val)} rows")

    save_combined(combined)