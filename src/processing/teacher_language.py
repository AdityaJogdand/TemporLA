# src/processing/teacher_language.py
"""
Teacher-Friendly Language Translator for TemporLA

Converts numeric-heavy, technical analytics output into simple,
human-readable, insight-driven language suitable for primary school teachers.

Core Principles:
- Avoid raw numbers where possible
- Convert differences into qualitative insights
- Always explain what it means
- Add pedagogical meaning to actions
- Keep tone friendly, calm, non-technical
- Keep it short (2-4 sentences)
"""

# =========================
# ACTION TO PEDAGOGICAL MEANING
# =========================

ACTION_MEANINGS = {
    "ESSAY": "writing to express understanding",
    "READING": "reading to learn",
    "ANNOTATION": "active thinking and reflection",
    "NAVIGATION": "exploring the learning materials",
    "INSTRUCTION": "following teacher guidance",
    "PLANNER": "organizing their work",
    "TIMER": "tracking time",
    "SEARCH_ANNOTATION": "searching and marking important parts",
}

# Default for unknown actions
DEFAULT_ACTION_MEANING = "engaging with learning activities"


# =========================
# QUALITATIVE DIFFERENCE MAPPINGS
# =========================

def get_qualitative_difference(ratio: float) -> str:
    """
    Convert a ratio into teacher-friendly language.

    Args:
        ratio: The ratio of A/B (e.g., 1.1 means A is 10% more than B)

    Returns:
        A qualitative description
    """
    if ratio < 1:
        # Flip to describe "less than"
        inverse_ratio = 1 / ratio
        if inverse_ratio < 1.1:
            return "about the same"
        elif inverse_ratio < 1.3:
            return "slightly less"
        elif inverse_ratio < 2:
            return "noticeably less"
        else:
            return "significantly less"

    if ratio < 1.1:
        return "about the same"
    elif ratio < 1.3:
        return "slightly more"
    elif ratio < 2:
        return "noticeably more"
    else:
        return "significantly more"


def get_qualitative_change(old_value: float, new_value: float) -> str:
    """
    Describe the change from old to new in teacher-friendly terms.
    """
    if old_value == 0:
        if new_value > 0:
            return "increased"
        return "stayed the same"

    change_ratio = new_value / old_value

    if 0.9 <= change_ratio <= 1.1:
        return "stayed about the same"
    elif 1.1 < change_ratio < 1.3:
        return "increased slightly"
    elif 1.3 <= change_ratio < 2:
        return "increased noticeably"
    elif change_ratio >= 2:
        return "increased significantly"
    elif 0.7 < change_ratio < 0.9:
        return "decreased slightly"
    elif 0.5 <= change_ratio <= 0.7:
        return "decreased noticeably"
    else:
        return "decreased significantly"


# =========================
# PROBABILITY/WEIGHT TO FREQUENCY LANGUAGE
# =========================

def probability_to_frequency(probability: float) -> str:
    """
    Convert a probability (0-1) or weight into frequency language.

    Examples:
        0.8+ -> "almost always"
        0.6-0.8 -> "usually"
        0.4-0.6 -> "sometimes"
        0.2-0.4 -> "occasionally"
        0.1-0.2 -> "rarely"
        <0.1 -> "very rarely"
    """
    if probability >= 0.8:
        return "almost always"
    elif probability >= 0.6:
        return "usually"
    elif probability >= 0.4:
        return "often"
    elif probability >= 0.2:
        return "sometimes"
    elif probability >= 0.1:
        return "occasionally"
    elif probability >= 0.05:
        return "rarely"
    else:
        return "very rarely"


# =========================
# ACTION DESCRIPTION HELPERS
# =========================

def describe_action(action: str) -> str:
    """
    Get the pedagogical meaning of an action.

    Args:
        action: The action code (e.g., "ESSAY", "READING")

    Returns:
        Teacher-friendly description
    """
    return ACTION_MEANINGS.get(action.upper(), DEFAULT_ACTION_MEANING)


def describe_transition(from_action: str, to_action: str, probability: float) -> str:
    """
    Describe a transition between actions in teacher-friendly language.

    Example:
        "After writing, students usually go back to reading"
    """
    from_meaning = describe_action(from_action)
    to_meaning = describe_action(to_action)
    frequency = probability_to_frequency(probability)

    return f"After {from_meaning}, students {frequency} {to_meaning}."


def describe_connection(action1: str, action2: str, weight: float) -> str:
    """
    Describe an ENA connection between two actions.

    Example:
        "Students frequently move between reading and writing,
         which suggests they are using reading to support their writing."
    """
    meaning1 = describe_action(action1)
    meaning2 = describe_action(action2)
    frequency = probability_to_frequency(weight)

    # Build pedagogical interpretation
    if action1 in ["READING", "ANNOTATION"] and action2 in ["ESSAY", "ANNOTATION"]:
        interpretation = "using what they read to support their writing"
    elif action1 in ["ESSAY", "ANNOTATION"] and action2 in ["READING", "ANNOTATION"]:
        interpretation = "checking their understanding while working"
    elif action1 == "INSTRUCTION" and action2 in ["ESSAY", "ANNOTATION", "READING"]:
        interpretation = "applying the guidance to their tasks"
    elif action1 == "NAVIGATION" and action2 == "INSTRUCTION":
        interpretation = "seeking guidance as they explore"
    elif action1 == "PLANNER" and action2 == "ESSAY":
        interpretation = "following their plan when writing"
    else:
        interpretation = f"connecting {meaning1} with {meaning2}"

    return f"Students {frequency} move between {meaning1} and {meaning2}, which suggests they are {interpretation}."


# =========================
# COUNT COMPARISON HELPERS
# =========================

def compare_counts(count_a: int, count_b: int, group_a: str = "Group A", group_b: str = "Group B") -> str:
    """
    Compare two counts in teacher-friendly language.

    Instead of: "Group A did 2540 essays and Group B did 2349"
    Say: "Group A wrote slightly more essays than Group B"
    """
    if count_a == count_b:
        return f"{group_a} and {group_b} did about the same amount."

    ratio = count_a / count_b if count_b > 0 else float('inf')
    comparison = get_qualitative_difference(ratio)

    action_desc = "activities"  # Default, can be customized

    if comparison == "about the same":
        return f"{group_a} and {group_b} engaged in {action_desc} at similar levels."
    elif comparison == "slightly more":
        return f"{group_a} did slightly more than {group_b}."
    elif comparison == "slightly less":
        return f"{group_a} did slightly less than {group_b}."
    elif comparison == "noticeably more":
        return f"{group_a} did noticeably more than {group_b}."
    elif comparison == "noticeably less":
        return f"{group_a} did noticeably less than {group_b}."
    elif comparison == "significantly more":
        return f"{group_a} did significantly more than {group_b}."
    else:
        return f"{group_a} did significantly less than {group_b}."


def describe_dominant_action(action: str, percentage: float, context: str = "") -> str:
    """
    Describe the most common action in a time period.

    Instead of: "ESSAY 45% (234)"
    Say: "Students spent most of this time writing"
    """
    meaning = describe_action(action)

    if percentage >= 50:
        return f"Students spent most of their time {meaning}."
    elif percentage >= 35:
        return f"Students spent much of this time {meaning}."
    elif percentage >= 20:
        return f"Students frequently engaged in {meaning}."
    else:
        return f"Students sometimes engaged in {meaning}."


# =========================
# TURNING POINT DESCRIPTION
# =========================

def describe_turning_point(from_action: str, to_action: str, from_pct: str, to_pct: str, time_bin: str) -> str:
    """
    Describe a behavioral shift in teacher-friendly terms.

    Instead of: "At t=30-40, dominant action changed from ESSAY(45%) to READING(38%)"
    Say: "Around this time, students shifted from writing to reading"
    """
    from_meaning = describe_action(from_action)
    to_meaning = describe_action(to_action)

    return f"Students shifted from {from_meaning} to {to_meaning}."


# =========================
# SUMMARY GENERATOR
# =========================

def generate_teacher_summary(
    turning_points: list,
    action_totals: dict,
    groups: list,
    is_single_group: bool = True
) -> str:
    """
    Generate a complete teacher-friendly summary from pre-computed data.

    All numbers are converted to qualitative language.
    Actions are described by their pedagogical meaning.
    Output is 2-4 short paragraphs.
    """
    paragraphs = []

    # Opening
    if is_single_group:
        paragraphs.append("Here's what happened during this learning session.")
    else:
        paragraphs.append(f"Here's what happened during this learning session across {len(groups)} groups.")

    # Overall patterns
    if action_totals:
        for group, actions in action_totals.items():
            if not actions:
                continue

            sorted_actions = sorted(actions.items(), key=lambda x: -x[1])
            top_action = sorted_actions[0][0] if sorted_actions else None

            if top_action:
                meaning = describe_action(top_action)
                if len(sorted_actions) > 1:
                    second_action = describe_action(sorted_actions[1][0])
                    paragraphs.append(f"Students spent most of their time {meaning}, followed by {second_action}.")
                else:
                    paragraphs.append(f"Students spent most of their time {meaning}.")

    # Turning points
    if turning_points:
        shift_descriptions = []
        for tp in turning_points[:3]:  # Limit to top 3 shifts
            shift = describe_turning_point(
                tp.get("from", ""),
                tp.get("to", ""),
                tp.get("change", ""),
                tp.get("change", ""),
                tp.get("bin", "")
            )
            shift_descriptions.append(shift)

        if shift_descriptions:
            paragraphs.append("During the session, " + " ".join(shift_descriptions[:2]))

    # Closing
    paragraphs.append("Overall, students stayed engaged with the learning activities throughout the session.")

    return " ".join(paragraphs)


# =========================
# TNA/ENA INTERPRETER
# =========================

def interpret_tna_transition(from_action: str, to_action: str, probability: float) -> str:
    """
    Interpret a TNA transition for teachers.

    Instead of: "ESSAY -> READING = 0.07"
    Say: "After writing, students occasionally return to reading to check their work"
    """
    meaning_from = describe_action(from_action)
    meaning_to = describe_action(to_action)
    frequency = probability_to_frequency(probability)

    # Add pedagogical context based on the transition type
    if from_action == "ESSAY" and to_action == "READING":
        context = "to review or gather more information"
    elif from_action == "READING" and to_action == "ANNOTATION":
        context = "to mark important points"
    elif from_action == "INSTRUCTION" and to_action == "ESSAY":
        context = "to apply what they learned"
    elif from_action == "ANNOTATION" and to_action == "ESSAY":
        context = "to develop their thoughts into writing"
    elif from_action == "NAVIGATION" and to_action == "INSTRUCTION":
        context = "to get back on track"
    elif from_action == "PLANNER" and to_action == "ESSAY":
        context = "to start writing based on their plan"
    else:
        context = ""

    if context:
        return f"After {meaning_from}, students {frequency} {meaning_to} {context}."
    else:
        return f"After {meaning_from}, students {frequency} {meaning_to}."


def interpret_ena_connection(action1: str, action2: str, weight: float) -> str:
    """
    Interpret an ENA connection for teachers.

    Instead of: "ESSAY <-> READING = 0.172"
    Say: "Students often move between writing and reading, showing they use both skills together"
    """
    meaning1 = describe_action(action1)
    meaning2 = describe_action(action2)
    frequency = probability_to_frequency(weight)

    # Pedagogical interpretations for common pairs
    if {action1, action2} == {"ESSAY", "READING"}:
        interpretation = "using reading and writing together to deepen understanding"
    elif {action1, action2} == {"ANNOTATION", "READING"}:
        interpretation = "actively engaging with text by marking key ideas"
    elif {action1, action2} == {"INSTRUCTION", "NAVIGATION"}:
        interpretation = "moving between following guidance and exploring independently"
    elif {action1, action2} == {"ESSAY", "ANNOTATION"}:
        interpretation = "connecting their own writing with reflective notes"
    elif {action1, action2} == {"PLANNER", "ESSAY"}:
        interpretation = "organizing their thoughts before or during writing"
    else:
        interpretation = f"linking {meaning1} with {meaning2}"

    return f"Students {frequency} move between {meaning1} and {meaning2}, which shows they are {interpretation}."


# =========================
# DIRECT ANSWER TRANSLATOR
# =========================

def translate_direct_answer(raw_answer: str, context: dict = None) -> str:
    """
    Translate a raw computed answer into teacher-friendly language.

    Handles:
    - Action counts
    - Group comparisons
    - TNA/ENA lookups
    """
    if not raw_answer:
        return raw_answer

    # If it looks like raw data output, translate it
    if "count=" in raw_answer or "probability =" in raw_answer or "weight =" in raw_answer:
        lines = raw_answer.split("\n")
        translated_lines = []

        for line in lines:
            if "count=" in line:
                # Extract action and count
                import re
                match = re.search(r'(\w+).*?count=(\d+)', line)
                if match:
                    action, count = match.groups()
                    meaning = describe_action(action)
                    translated_lines.append(f"  - {meaning}: observed {count} times")
                else:
                    translated_lines.append(line)
            elif "probability =" in line or "weight =" in line:
                # Extract the numeric value
                import re
                match = re.search(r'[\d.]+', line.split("=")[-1])
                if match:
                    value = float(match.group())
                    frequency = probability_to_frequency(value)
                    translated_lines.append(f"  - This happens {frequency}")
                else:
                    translated_lines.append(line)
            else:
                translated_lines.append(line)

        return "\n".join(translated_lines)

    return raw_answer
