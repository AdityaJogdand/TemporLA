# llm.py

import json
import os
import re
import pandas as pd
import logging
import warnings
from dotenv import load_dotenv

warnings.filterwarnings("ignore")

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage

# Import teacher-friendly language module
from src.processing.teacher_language import (
    describe_action,
    describe_transition,
    describe_connection,
    compare_counts,
    describe_dominant_action,
    describe_turning_point,
    generate_teacher_summary,
    interpret_tna_transition,
    interpret_ena_connection,
    probability_to_frequency,
    translate_direct_answer,
    get_qualitative_difference,
)

load_dotenv()


def strip_markdown(text: str) -> str:
    """
    Remove common markdown formatting from LLM responses so output
    reads as plain, friendly text — no **bold**, *italic*, etc.
    """
    # Remove bold (**text** or __text__)
    text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
    text = re.sub(r'__(.*?)__', r'\1', text)
    # Remove italic (*text* or _text_)
    text = re.sub(r'\*(.*?)\*', r'\1', text)
    text = re.sub(r'_(.*?)_', r'\1', text)
    # Remove inline code (`text`)
    text = re.sub(r'`(.*?)`', r'\1', text)
    # Remove markdown headers (## Heading → Heading)
    text = re.sub(r'^#{1,6}\s+', '', text, flags=re.MULTILINE)
    # Remove horizontal rules
    text = re.sub(r'^[-*_]{3,}\s*$', '', text, flags=re.MULTILINE)
    # Remove blockquotes
    text = re.sub(r'^>\s+', '', text, flags=re.MULTILINE)
    # Collapse multiple blank lines into one
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def get_available_actions(data: dict) -> list[str]:
    """
    Extract unique actions dynamically from the raw_rows data.
    Falls back to 'action' or 'behavior' column depending on dataset.
    """
    rows = data.get("raw_rows", [])
    if not rows:
        return []

    df = pd.DataFrame(rows)
    behavior_col = "action" if "action" in df.columns else "behavior"

    if behavior_col not in df.columns:
        return []

    unique_actions = df[behavior_col].dropna().unique().tolist()
    return sorted([a for a in unique_actions if isinstance(a, str) and a.strip()])


# =========================
# LOAD TNA & ENA FROM MARKDOWN
# =========================

def load_tna_data(path="data/raw/tna.md") -> list[dict]:
    """
    Parse tna.md markdown table into a list of dicts:
    [{"from_action": ..., "to_action": ..., "probability": ...}, ...]
    """
    if not os.path.exists(path):
        logging.warning(f"TNA file not found: {path}")
        return []

    rows = []
    with open(path, "r") as f:
        lines = [l.strip() for l in f if l.strip() and not l.strip().startswith("|:") and not l.strip().startswith("|--")]

    for line in lines:
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) == 3 and parts[0] != "from_action":
            try:
                rows.append({
                    "from_action": parts[0],
                    "to_action": parts[1],
                    "probability": float(parts[2])
                })
            except ValueError:
                continue
    return rows


def load_ena_data(path="data/raw/ena.md") -> list[dict]:
    """
    Parse ena.md markdown table into a list of dicts:
    [{"from_code": ..., "to_code": ..., "weight": ...}, ...]
    """
    if not os.path.exists(path):
        logging.warning(f"ENA file not found: {path}")
        return []

    rows = []
    with open(path, "r") as f:
        lines = [l.strip() for l in f if l.strip() and not l.strip().startswith("|:") and not l.strip().startswith("|--")]

    for line in lines:
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) == 3 and parts[0] != "from_code":
            try:
                rows.append({
                    "from_code": parts[0],
                    "to_code": parts[1],
                    "weight": float(parts[2])
                })
            except ValueError:
                continue
    return rows


def build_tna_summary(tna_data: list[dict]) -> str:
    """Build a compact text summary of TNA transitions for prompt injection."""
    if not tna_data:
        return ""
    lines = ["TNA Transition Probabilities (from → to = probability):"]
    from_actions = {}
    for row in tna_data:
        fa = row["from_action"]
        if fa not in from_actions:
            from_actions[fa] = []
        from_actions[fa].append((row["to_action"], row["probability"]))

    for fa in sorted(from_actions):
        transitions = sorted(from_actions[fa], key=lambda x: -x[1])
        parts = ", ".join(f"{ta}={prob}" for ta, prob in transitions)
        lines.append(f"  {fa} → {parts}")
    return "\n".join(lines)


def build_ena_summary(ena_data: list[dict]) -> str:
    """Build a compact text summary of ENA edge weights for prompt injection."""
    if not ena_data:
        return ""
    lines = ["ENA Co-occurrence Edge Weights (from ↔ to = weight):"]
    sorted_edges = sorted(ena_data, key=lambda x: -x["weight"])
    for row in sorted_edges:
        lines.append(f"  {row['from_code']} ↔ {row['to_code']} = {row['weight']}")
    return "\n".join(lines)


# =========================
# LOAD DATA
# =========================

def load_combined(path="data/processed/combined.json"):
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Missing combined data: {path}. Run aggregate.py first."
        )
    with open(path, "r") as f:
        return json.load(f)


# =========================
# BUILD COMPACT TIMELINE (Python only, zero LLM cost)
# =========================

def detect_turning_points(window_stats: dict, real_groups: list, min_rows: int) -> list[dict]:
    """
    Detect significant behavioral shifts between consecutive bins.
    Returns list of turning points with bin, group, old_action, new_action, change_magnitude.
    Pure Python - zero LLM cost, zero hallucination.
    """
    turning_points = []
    sorted_keys = sorted(window_stats.keys(), key=lambda x: float(x.split("=")[1].split("-")[0]))

    for i in range(1, len(sorted_keys)):
        prev_key = sorted_keys[i - 1]
        curr_key = sorted_keys[i]

        for group in (real_groups if real_groups else ["ALL"]):
            prev_entry = window_stats[prev_key].get(group, "")
            curr_entry = window_stats[curr_key].get(group, "")

            if "sparse" in prev_entry or "sparse" in curr_entry:
                continue

            prev_action_match = re.match(r'^([A-Z_]+)(\d+)%', prev_entry)
            curr_action_match = re.match(r'^([A-Z_]+)(\d+)%', curr_entry)

            if not prev_action_match or not curr_action_match:
                continue

            prev_action = prev_action_match.group(1)
            curr_action = curr_action_match.group(1)
            prev_pct = int(prev_action_match.group(2))
            curr_pct = int(curr_action_match.group(2))

            if prev_action != curr_action:
                turning_points.append({
                    "bin": curr_key,
                    "group": group,
                    "from": prev_action,
                    "to": curr_action,
                    "change": f"{prev_pct}%→{curr_pct}%"
                })

    return turning_points


def build_compact_timeline(
    data: dict,
    t_start: float = None,
    t_end: float = None,
    num_bins: int = 10,
    min_rows: int = 3
) -> tuple[str, dict]:
    """
    Returns:
        - timeline_str: Compact timeline string
        - meta: dict with turning_points, group_stats, action_totals
    """
    rows = data.get("raw_rows", [])
    if not rows:
        return "", {}

    df = pd.DataFrame(rows)
    behavior_col = "action" if "action" in df.columns else "behavior"

    all_groups     = df["group"].unique().tolist()
    real_groups    = sorted([g for g in all_groups if g != "ALL"])
    is_single_group = len(real_groups) == 0
    groups_to_use = real_groups if real_groups else ["ALL"]

    actual_min = float(df["timestamp"].min())
    actual_max = float(df["timestamp"].max())

    t_start = t_start if t_start is not None else actual_min
    t_end   = t_end   if t_end   is not None else actual_max

    t_start = max(t_start, actual_min)
    t_end   = min(t_end,   actual_max)

    if t_start >= t_end:
        return "", {}

    duration = t_end - t_start
    bin_size = duration / num_bins

    df_slice = df[
        (df["timestamp"] >= t_start) &
        (df["timestamp"] <= t_end)
    ].copy()

    if df_slice.empty:
        return "", {}

    df_slice["bin"] = ((df_slice["timestamp"] - t_start) / bin_size).apply(
        lambda x: min(int(x), num_bins - 1)
    )

    window_stats = {}
    overall_counts = {}

    df_groups = df_slice[df_slice["group"].isin(groups_to_use)]

    for (bin_idx, group), subset in df_groups.groupby(["bin", "group"]):
        total_count = len(subset)
        bin_start   = round(t_start + bin_idx * bin_size, 1)
        bin_end     = round(t_start + (bin_idx + 1) * bin_size, 1)
        key         = f"t={bin_start}-{bin_end}"

        if key not in window_stats:
            window_stats[key] = {}

        if total_count < min_rows:
            window_stats[key][group] = f"sparse n={total_count}"
            continue

        vc = subset[behavior_col].value_counts()
        top2 = vc.head(2)
        top2_str = ", ".join(
            f"{action}{round(count/total_count*100)}%({count})"
            for action, count in top2.items()
        )
        window_stats[key][group] = f"{top2_str} total={total_count}"

    df_all = df_slice[df_slice["group"].isin(groups_to_use)]
    for bin_idx, subset in df_all.groupby("bin"):
        bin_start = round(t_start + bin_idx * bin_size, 1)
        bin_end   = round(t_start + (bin_idx + 1) * bin_size, 1)
        key       = f"t={bin_start}-{bin_end}"
        overall_counts[key] = len(subset)

    action_totals = {}
    for group in groups_to_use:
        df_g = df_slice[df_slice["group"] == group]
        action_totals[group] = df_g[behavior_col].value_counts().to_dict()

    buckets = []
    for window_key in sorted(window_stats.keys(), key=lambda x: float(x.split("=")[1].split("-")[0])):
        groups = window_stats[window_key]
        overall = overall_counts.get(window_key, 0)

        if is_single_group:
            entry = groups.get("ALL", "no data")
            buckets.append(f"{window_key} | {entry} [overall={overall}]")
        else:
            group_parts = []
            for g in groups_to_use:
                entry = groups.get(g, "no data")
                group_parts.append(f"{g}:{entry}")
            buckets.append(f"{window_key} | {' | '.join(group_parts)} [overall={overall}]")

    turning_points = detect_turning_points(window_stats, real_groups if real_groups else ["ALL"], min_rows)

    meta = {
        "turning_points": turning_points,
        "action_totals": action_totals,
        "total_rows": len(df_slice),
        "groups": real_groups if real_groups else ["ALL"],
        "is_single_group": is_single_group
    }

    return "\n".join(buckets), meta


# =========================
# BUILD TEMPORAL REFERENCE (for prompt grounding)
# =========================

def build_temporal_reference(data: dict) -> str:
    """
    Extract aggregated counts per action per group from the temporal section.
    Injected into the prompt so the LLM has global context for group patterns.
    """
    temporal = data.get("temporal", {})
    if not temporal:
        return ""

    lines = ["Reference — total action counts per group:"]

    by_group = temporal.get("by_group", {})
    if by_group:
        for group, bins in by_group.items():
            action_counts = {}
            for bin_data in bins.values():
                for action, count in bin_data.items():
                    action_counts[action] = action_counts.get(action, 0) + count
            action_str = ", ".join(f"{a}={c}" for a, c in sorted(action_counts.items(), key=lambda x: -x[1]))
            lines.append(f"  Group {group}: {action_str}")

    overall_bins = temporal.get("overall", {})
    if overall_bins:
        overall_counts = {}
        for bin_data in overall_bins.values():
            for action, count in bin_data.items():
                overall_counts[action] = overall_counts.get(action, 0) + count
        action_str = ", ".join(f"{a}={c}" for a, c in sorted(overall_counts.items(), key=lambda x: -x[1]))
        lines.append(f"  Overall: {action_str}")

    return "\n".join(lines)


# =========================
# CLI TIME SLIDER HELPER
# =========================

def prompt_time_slider(data: dict) -> tuple[float, float]:
    """
    Interactive CLI slider — shows the available time range
    and asks the user to pick a start and end.
    """
    rows = data.get("raw_rows", [])
    if not rows:
        return None, None

    df = pd.DataFrame(rows)
    t_min = float(df["timestamp"].min())
    t_max = float(df["timestamp"].max())

    print(f"\nTime Slider")
    print(f"   Full range: t={t_min} to t={t_max}")
    print(f"   Press Enter to use the full range, or type a custom start and end.\n")

    while True:
        raw = input(f"   Start time [{t_min}]: ").strip()
        if raw == "":
            t_start = t_min
            break
        try:
            t_start = float(raw)
            if t_min <= t_start < t_max:
                break
            else:
                print(f"   Please enter a value between {t_min} and {t_max - 1}.")
        except ValueError:
            print("   Please enter a number.")

    while True:
        raw = input(f"   End time   [{t_max}]: ").strip()
        if raw == "":
            t_end = t_max
            break
        try:
            t_end = float(raw)
            if t_start < t_end <= t_max:
                break
            else:
                print(f"   Please enter a value between {t_start + 1} and {t_max}.")
        except ValueError:
            print("   Please enter a number.")

    print(f"\n   Selected: t={t_start} to t={t_end} (duration: {round(t_end - t_start, 1)} units)\n")

    return t_start, t_end


# =========================
# CHATBOT CLASS
# =========================

class AnalyticsChatbot:

    def __init__(self, model_name="gemma-3-27b-it"):

        api_key = os.getenv("GOOGLE_API_KEY")

        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in .env")

        self.llm = ChatGoogleGenerativeAI(
            model=model_name,
            temperature=0.3,
            google_api_key=api_key
        )

        self.history = []

        self.tna_data = load_tna_data()
        self.ena_data = load_ena_data()
        self.tna_summary = build_tna_summary(self.tna_data)
        self.ena_summary = build_ena_summary(self.ena_data)
        if self.tna_data:
            print(f"Loaded {len(self.tna_data)} TNA transitions.")
        if self.ena_data:
            print(f"Loaded {len(self.ena_data)} ENA edges.")

        try:
            print("Loading data...")
            self.data = load_combined()
            print("Data loaded successfully.")
        except Exception as e:
            print(f"Error loading data: {e}")
            self.data = {}

    # =========================
    # MAIN QUERY FUNCTION
    # =========================

    def _compute_direct_answer(self, query: str) -> str:
        """
        Direct computation for deterministic queries (NO LLM).
        Returns teacher-friendly, insight-driven answers.
        Handles:
        - ENA correlations
        - Action counts / comparisons
        """
        query_lower = query.lower()

        # 1. TNA DIRECT LOOKUP
        if "tna" in query_lower or "transition" in query_lower or "after" in query_lower:
            actions = get_available_actions(self.data)
            found_actions = [a for a in actions if a.lower() in query_lower]

            if found_actions and self.tna_data:
                if len(found_actions) >= 2:
                    a1, a2 = found_actions[:2]
                    interpretations = []
                    for row in self.tna_data:
                        if row["from_action"] == a1 and row["to_action"] == a2:
                            interpretations.append(interpret_tna_transition(a1, a2, row['probability']))
                        elif row["from_action"] == a2 and row["to_action"] == a1:
                            interpretations.append(interpret_tna_transition(a2, a1, row['probability']))
                    if interpretations:
                        return " ".join(interpretations)
                    return f"I don't have enough data on transitions between {describe_action(a1)} and {describe_action(a2)}."

                else:
                    action = found_actions[0]
                    outgoing = [r for r in self.tna_data if r["from_action"] == action]
                    incoming = [r for r in self.tna_data if r["to_action"] == action]

                    if outgoing or incoming:
                        result = f"After {describe_action(action)}, students tend to:\n"
                        for r in sorted(outgoing, key=lambda x: -x["probability"])[:3]:
                            freq = probability_to_frequency(r["probability"])
                            result += f"- {freq} {describe_action(r['to_action'])}\n"
                        for r in sorted(incoming, key=lambda x: -x["probability"])[:3]:
                            freq = probability_to_frequency(r["probability"])
                            result += f"- Students {freq} move to {describe_action(action)} after {describe_action(r['from_action'])}\n"
                        return result.strip()

                    return f"I don't have enough data on what happens after {describe_action(action)}."

        # 2. ENA DIRECT LOOKUP
        if "ena" in query_lower or "correlation" in query_lower or "co-occurrence" in query_lower or "connection" in query_lower:
            actions = get_available_actions(self.data)
            found_actions = [a for a in actions if a.lower() in query_lower]

            if found_actions and self.ena_data:
                if len(found_actions) >= 2:
                    a1, a2 = found_actions[:2]
                    interpretations = []
                    for row in self.ena_data:
                        if (row["from_code"] == a1 and row["to_code"] == a2) or \
                           (row["from_code"] == a2 and row["to_code"] == a1):
                            interpretations.append(interpret_ena_connection(a1, a2, row['weight']))
                    if interpretations:
                        return " ".join(interpretations)
                else:
                    action = found_actions[0]
                    edges = [r for r in self.ena_data
                             if r["from_code"] == action or r["to_code"] == action]
                    if edges:
                        result = f"Here's how {describe_action(action)} connects to other activities:\n"
                        for r in sorted(edges, key=lambda x: -x["weight"])[:5]:
                            other = r["to_code"] if r["from_code"] == action else r["from_code"]
                            freq = probability_to_frequency(r["weight"])
                            result += f"- {freq} linked with {describe_action(other)}\n"
                        return result

            ena_groups = self.data.get("ena_groups", {})
            if len(found_actions) >= 2 and ena_groups:
                a1, a2 = found_actions[:2]
                key1 = f"{a1}<->{a2}"
                key2 = f"{a2}<->{a1}"

                group_values = {}
                for group, relations in ena_groups.items():
                    value = relations.get(key1) or relations.get(key2)
                    if value:
                        group_values[group] = value

                if group_values:
                    # Compare groups qualitatively
                    if len(group_values) >= 2:
                        groups_list = list(group_values.keys())
                        values_list = list(group_values.values())
                        max_group = groups_list[values_list.index(max(values_list))]
                        min_group = groups_list[values_list.index(min(values_list))]

                        ratio = max(group_values.values()) / min(group_values.values()) if min(group_values.values()) > 0 else float('inf')
                        comparison = get_qualitative_difference(ratio)

                        return f"Students in {max_group} show {comparison} connection between {describe_action(a1)} and {describe_action(a2)} compared to other groups."

            return f"I don't have enough data on how {describe_action(found_actions[0] if found_actions else 'this activity')} connects to other activities."

        # 3. ACTION COUNT / COMPARISON
        df = pd.DataFrame(self.data.get("raw_rows", []))
        if df.empty:
            return None

        behavior_col = "action" if "action" in df.columns else "behavior"
        groups = [g for g in df["group"].unique() if g != "ALL"]

        action_keywords = get_available_actions(self.data)

        for action in action_keywords:
            if action.lower() in query_lower:

                df_action = df[df[behavior_col] == action]

                if df_action.empty:
                    return f"I don't see any data on {describe_action(action)}."

                df_action = df_action[df_action["group"] != "ALL"]

                if df_action.empty:
                    return f"I don't have data on {describe_action(action)} for specific groups."

                group_stats = df_action.groupby("group").agg(
                    count=(behavior_col, "count"),
                    mean_time=("timestamp", lambda x: x.max() - x.min())
                ).reset_index()

                action_meaning = describe_action(action)

                if "attention" in query_lower or "focus" in query_lower or "time" in query_lower:
                    best = group_stats.loc[group_stats["count"].idxmax()]

                    # Build teacher-friendly comparison
                    comparisons = []
                    for _, row in group_stats.iterrows():
                        comparisons.append((row['group'], row['count']))

                    if len(comparisons) >= 2:
                        comparisons.sort(key=lambda x: -x[1])
                        result = f"Regarding {action_meaning}:\n"
                        prev_count = None
                        for i, (grp, cnt) in enumerate(comparisons):
                            if i == 0:
                                result += f"- Group {grp} engaged in this the most\n"
                            else:
                                if prev_count:
                                    cmp = get_qualitative_difference(cnt / prev_count)
                                    result += f"- Group {grp} did {cmp}\n"
                                else:
                                    result += f"- Group {grp}: {cnt} times\n"
                            prev_count = cnt

                        return result.strip()

                    best = group_stats.loc[group_stats["count"].idxmax()]
                    return f"Group {best['group']} spent the most time {action_meaning}."

                elif any(k in query_lower for k in ["highest", "most", "largest", "max"]):
                    best = group_stats.loc[group_stats["count"].idxmax()]
                    return f"Group {best['group']} engaged in {action_meaning} the most."

                elif any(k in query_lower for k in ["lowest", "least", "smallest", "min"]):
                    best = group_stats.loc[group_stats["count"].idxmin()]
                    return f"Group {best['group']} engaged in {action_meaning} the least."

                # Default: compare all groups
                if len(group_stats) >= 2:
                    comparisons = []
                    for _, row in group_stats.iterrows():
                        comparisons.append((row['group'], row['count']))
                    comparisons.sort(key=lambda x: -x[1])

                    result = f"Here's how groups compare with {action_meaning}:\n"
                    for i, (grp, cnt) in enumerate(comparisons):
                        if i == 0:
                            result += f"- Group {grp} did this the most\n"
                        else:
                            prev = comparisons[0][1]
                            cmp = get_qualitative_difference(cnt / prev)
                            result += f"- Group {grp} did {cmp} than the top group\n"
                    return result.strip()

                break

        return None

    def ask(self, query: str) -> str:
        """
        Optimized for minimum tokens and zero hallucination.
        Uses direct computation for all analytical queries.
        Strips markdown from LLM responses for clean plain-text output.
        """
        # If user asks for a narrative or summary, use the specialized function
        query_lower = query.lower()
        if any(k in query_lower for k in ["story", "narrative", "summarize the whole", "give me a summary"]):
            return self.generate_story_summary()

        direct_facts = self._compute_direct_answer(query)
        temporal_reference = build_temporal_reference(self.data)

        if direct_facts:
            context = direct_facts
            context_source = "Data (Python-computed, verified):"
        else:
            context = "No direct computation matched. Use the reference data below."
            context_source = "Reference data:"

        if temporal_reference:
            context = f"{temporal_reference}\n\n{context}"

        if self.tna_summary:
            context = f"{self.tna_summary}\n\n{context}"
        if self.ena_summary:
            context = f"{self.ena_summary}\n\n{context}"

        short_history = self.history[-1:]

        system_content = f"""You are a friendly assistant helping teachers understand student learning behavior.

{context_source}
{context}

IMPORTANT - Write for teachers, not researchers:
- Use simple, warm language like you're talking to a colleague
- Avoid raw numbers - say "most students" instead of "73%", "frequently" instead of "0.85"
- Describe actions by their learning meaning: "writing to express understanding" not "ESSAY"
- Compare groups gently: "Group A wrote slightly more" not "Group A: 2540, Group B: 2349"
- Explain what patterns mean for learning, not just what they are
- If something isn't in the data, say "I don't have enough information about that"
- Keep it to 2-4 short sentences
- No markdown, no bullet points, no headers - just friendly plain text"""

        is_gemma = "gemma" in str(self.llm.model).lower()

        if is_gemma:
            combined_prompt = f"CONTEXT:\n{system_content}\n\nQUESTION: {query}"
            messages = []
            for h in short_history:
                messages.append(HumanMessage(content=f"Q: {h['user']}"))
                messages.append(HumanMessage(content=f"A: {h['bot']}"))
            messages.append(HumanMessage(content=combined_prompt))
        else:
            messages = [SystemMessage(content=system_content)]
            for h in short_history:
                messages.append(HumanMessage(content=h['user']))
                messages.append(HumanMessage(content=h['bot']))
            messages.append(HumanMessage(content=query))

        response = self.llm.invoke(messages)
        answer = strip_markdown(response.content)

        self.history.append({"user": query, "bot": answer})
        return answer

    def ask_stream(self, query: str):
        """
        Streaming version of ask.
        Yields chunks of the response as they arrive.
        Strips markdown from the final assembled response.
        """
        # If user asks for a narrative or summary, use the specialized function (non-streaming for now but returns full)
        query_lower = query.lower()
        if any(k in query_lower for k in ["story", "narrative", "summarize the whole", "give me a summary"]):
            story = self.generate_story_summary()
            yield story
            return

        direct_facts = self._compute_direct_answer(query)
        temporal_reference = build_temporal_reference(self.data)

        if direct_facts:
            self.history.append({"user": query, "bot": direct_facts})
            yield direct_facts
            return

        context = "No direct computation matched. Use the reference data below."
        context_source = "Reference data:"

        if temporal_reference:
            context = f"{temporal_reference}\n\n{context}"

        if self.tna_summary:
            context = f"{self.tna_summary}\n\n{context}"
        if self.ena_summary:
            context = f"{self.ena_summary}\n\n{context}"

        short_history = self.history[-1:]

        system_content = f"""You are a friendly assistant helping teachers understand student learning behavior.

{context_source}
{context}

IMPORTANT - Write for teachers, not researchers:
- Use simple, warm language like you're talking to a colleague
- Avoid raw numbers - say "most students" instead of "73%", "frequently" instead of "0.85"
- Describe actions by their learning meaning: "writing to express understanding" not "ESSAY"
- Compare groups gently: "Group A wrote slightly more" not "Group A: 2540, Group B: 2349"
- Explain what patterns mean for learning, not just what they are
- If something isn't in the data, say "I don't have enough information about that"
- Keep it to 2-4 short sentences
- No markdown, no bullet points, no headers - just friendly plain text"""

        is_gemma = "gemma" in str(self.llm.model).lower()

        if is_gemma:
            combined_prompt = f"CONTEXT:\n{system_content}\n\nQUESTION: {query}"
            messages = []
            for h in short_history:
                messages.append(HumanMessage(content=f"Q: {h['user']}"))
                messages.append(HumanMessage(content=f"A: {h['bot']}"))
            messages.append(HumanMessage(content=combined_prompt))
        else:
            messages = [SystemMessage(content=system_content)]
            for h in short_history:
                messages.append(HumanMessage(content=h['user']))
                messages.append(HumanMessage(content=h['bot']))
            messages.append(HumanMessage(content=query))

        full_response = ""
        for chunk in self.llm.stream(messages):
            content = chunk.content
            full_response += content
            yield content

        # Strip markdown from the full assembled response and store clean version
        clean_response = strip_markdown(full_response)
        self.history.append({"user": query, "bot": clean_response})

    # =========================
    # STORY SUMMARY FUNCTION
    # =========================

    def generate_story_summary(
        self,
        t_start: float = None,
        t_end: float = None,
        num_bins: int = 10,
        min_rows: int = 3
    ) -> str:
        """
        Generates a friendly narrative summary with pre-computed statistics.
        All factual claims are computed in Python — LLM only provides narrative framing.
        """
        compact_timeline, meta = build_compact_timeline(
            self.data,
            t_start=t_start,
            t_end=t_end,
            num_bins=num_bins,
            min_rows=min_rows
        )

        if not compact_timeline or not meta:
            return "No data found in the selected time range. Try a wider slice."

        print("\nCompact Timeline (sent to LLM):")
        print(compact_timeline)
        print()

        groups = meta["groups"]
        is_single_group = meta["is_single_group"]
        turning_points = meta["turning_points"]
        action_totals = meta["action_totals"]
        total_rows = meta["total_rows"]

        available_actions = get_available_actions(self.data)

        # Convert turning points to teacher-friendly descriptions
        if turning_points:
            tp_lines = []
            for tp in turning_points:
                shift_desc = describe_turning_point(
                    tp.get("from", ""),
                    tp.get("to", ""),
                    tp.get("change", ""),
                    tp.get("change", ""),
                    tp.get("bin", "")
                )
                tp_lines.append(f"  - {tp['bin']}: {shift_desc}")
            turning_points_str = "\n".join(tp_lines)
        else:
            turning_points_str = "  No major shifts in activity detected"

        # Convert action frequencies to teacher-friendly format
        freq_lines = []
        for group, actions in action_totals.items():
            sorted_actions = sorted(actions.items(), key=lambda x: -x[1])[:3]
            # Use qualitative descriptions instead of raw counts
            if sorted_actions:
                top_action = describe_action(sorted_actions[0][0])
                second_action = describe_action(sorted_actions[1][0]) if len(sorted_actions) > 1 else None
                if second_action:
                    freq_lines.append(f"  {group}: mostly {top_action}, then {second_action}")
                else:
                    freq_lines.append(f"  {group}: mostly {top_action}")
        freq_str = "\n".join(freq_lines)

        slice_desc = f"t={t_start} to t={t_end}" if t_start is not None else "full session"
        group_context = "overall (no groups)" if is_single_group else f"groups: {', '.join(groups)}"

        prompt = f"""
You are a behavioral data scientist explaining learning patterns to a teacher.
Write a structured narrative summary called "LLM-Generated Temporal Narrative".

DATA CONTEXT:
- Total task duration: approx. {round(total_rows * (t_end - t_start) / len(self.data.get('raw_rows', [1])), 1) if t_start is not None else "45"} minutes
- Time Slice: {slice_desc}
- Groups: {group_context}

TIMELINE DATA:
{compact_timeline}

PRE-COMPUTED BEHAVIORAL SHIFTS:
{turning_points_str}

ACTION FREQUENCIES:
{freq_str}

AVAILABLE ACTION CODES: [{", ".join(available_actions)}]

WRITING RULES:
1. START with the header: "LLM-Generated Temporal Narrative" on its own line.
2. NARRATIVE STYLE: Write exactly 10 to 12 sentences divided into 3-4 paragraphs.
3. SENTENCE MARKERS: END EVERY SINGLE SENTENCE with a sequential marker: [S1], [S2], [S3], etc.
4. ACTION TYPES: Always use the UPPERCASE action code (e.g., ESSAY, READING) followed by its description (e.g., "writing to express understanding").
   Example: "Learners focused on INSTRUCTION (following teacher guidance) and NAVIGATION (exploring materials) [S2]."
5. TIME REFERENCES: Use specific minute ranges from the timeline (e.g., "Initially (0-6 minutes)", "From minutes 7-21").
6. TONE: Professional, analytical, but clear for a teacher.
7. NO raw numbers like counts or percentages unless they are time minutes.
8. NO markdown, NO bullet points, NO bolding.

STRUCTURE:
- Paragraph 1: Overview of the whole task and the initial orientation phase.
- Paragraph 2: The shift into core activity (e.g. essay writing) and supporting actions.
- Paragraph 3: Later phase patterns, including shifts in intensity or strategy.
- Paragraph 4: Final wrap-up and overall evolution.
"""

        is_gemma = "gemma" in str(self.llm.model).lower()

        if is_gemma:
            messages = [HumanMessage(content=prompt)]
        else:
            messages = [
                SystemMessage(content="You are explaining student learning patterns to a teacher. Use warm, simple language. No jargon, no raw numbers, no markdown. Just friendly plain text."),
                HumanMessage(content=prompt)
            ]

        response = self.llm.invoke(messages)
        return strip_markdown(response.content)


# =========================
# TEST RUN
# =========================

if __name__ == "__main__":

    bot = AnalyticsChatbot()

    if bot.data.get("raw_rows"):
        df_info     = pd.DataFrame(bot.data["raw_rows"])
        t_min       = df_info["timestamp"].min()
        t_max       = df_info["timestamp"].max()
        all_groups  = sorted(df_info["group"].unique().tolist())
        real_groups = [g for g in all_groups if g != "ALL"]
        print(f"\nDataset range: t={t_min} to t={t_max}")
        print(f"Groups found: {real_groups if real_groups else ['ALL (no groups)']}")

    print("\nHey! I'm your TemporLA assistant.")
    print("Ask me anything about your behavioral data — I'll keep it simple.\n")
    print("A few things you can try:")
    print("  'story'        → get a plain-English summary of the whole session")
    print("  'story slice'  → focus on a specific time window")
    print("  'exit'         → quit\n")

    while True:
        query = input("You: ").strip()

        if query.lower() == "exit":
            break

        elif query.lower() == "story":
            print("\nGenerating summary...\n")
            story = bot.generate_story_summary()
            print("Story:\n", story, "\n")

        elif query.lower() == "story slice":
            t_start, t_end = prompt_time_slider(bot.data)
            print("Generating summary for selected slice...\n")
            story = bot.generate_story_summary(t_start=t_start, t_end=t_end)
            print("Story:\n", story, "\n")

        else:
            response = bot.ask(query)
            print("\nBot:", response, "\n")