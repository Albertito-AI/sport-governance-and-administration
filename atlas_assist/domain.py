"""Bound repeat engagement for the participation exercise in case 09."""

DESCRIPTION = (
    "Use aggregate counts for one cohort and follow-up window. Bound repeat attendance, "
    "show how many unknown outcomes could change a benchmark and flag survey method changes."
)
_COUNT = {"type": "integer", "minimum": 0, "maximum": 100000000}
SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "unique_entrants": dict(_COUNT, minimum=1),
        "confirmed_repeats": _COUNT, "confirmed_non_returns": _COUNT,
        "window_weeks": {"type": "integer", "minimum": 1, "maximum": 520},
        "benchmark_percent": {"type": "integer", "minimum": 1, "maximum": 100},
        "survey_method_changed": {"type": "boolean"},
    },
    "required": ["unique_entrants", "confirmed_repeats", "confirmed_non_returns",
                 "window_weeks", "benchmark_percent"],
}
# The benchmark is illustrative. Unmatched headcounts cannot establish non-return.
EXAMPLE = {
    "unique_entrants": 200, "confirmed_repeats": 126, "confirmed_non_returns": 0,
    "window_weeks": 8, "benchmark_percent": 70, "survey_method_changed": True,
}


def analyse(data: dict) -> dict:
    size = data["unique_entrants"]
    low = data["confirmed_repeats"]
    high = size - data["confirmed_non_returns"]
    if low > high:
        return {"review": "The two confirmed groups exceed the cohort. Reconcile unique entrants first."}
    # Ceiling in whole people, without rounding the percentage to decide a threshold.
    threshold = (size * data["benchmark_percent"] + 99) // 100
    if threshold <= low:
        comparison = "reached even at lower bound"
    elif threshold > high:
        comparison = "unreachable even at upper bound"
    else:
        comparison = "depends on unknown outcomes"
    changes = data.get("survey_method_changed")
    survey = ("Break the series and seek a bridging study before comparing district surveys."
              if changes else "Check sampling, dates, denominators and channel coverage before comparison.")
    return {
        "window_weeks": data["window_weeks"], "unique_entrants": size,
        "unknown_outcomes": high - low, "repeat_count_bounds": [low, high],
        "repeat_percent_bounds_rounded": [round(100 * n / size, 4) for n in (low, high)],
        "benchmark_percent": data["benchmark_percent"], "minimum_count_for_benchmark": threshold,
        "additional_confirmations_needed": max(0, threshold - low) if threshold <= high else None,
        "benchmark_comparison": comparison, "survey_review": survey,
        "next_check": "Verify each centre covered the whole window. Missing scans are unknown outcomes. "
                      "These cohort bounds cannot establish a district effect or determine grant renewal.",
    }
