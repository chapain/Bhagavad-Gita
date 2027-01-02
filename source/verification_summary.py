"""Accounting for the verification ledger without overclaiming review coverage.

``shankara-bhashya`` is a Sanskrit commentary, not an outside translation.
Keep those two evidence classes separate so a green health report cannot turn
one into the other.
"""

TRANSLATION_WITNESSES = frozenset({
    "besant-1922",
    "telang-1882",
    "arnold-1885",
    "ramanuja-bhashya",
    "jnaneshwari",
})


def summarize(entries):
    """Return metadata-only counts for a mapping or iterable of ledger entries."""
    if isinstance(entries, dict):
        entries = entries.values()
    entries = list(entries)

    def witnesses(entry):
        return set(entry.get("witnesses") or [])

    any_witness = sum(bool(witnesses(entry)) for entry in entries)
    translation = sum(
        bool(TRANSLATION_WITNESSES & witnesses(entry)) for entry in entries
    )
    return {
        "entries": len(entries),
        "dated": sum(bool(entry.get("date")) for entry in entries),
        "sanskrit_read": sum(bool(entry.get("sanskrit_read")) for entry in entries),
        "any_witness": any_witness,
        "shankara": sum("shankara-bhashya" in witnesses(entry) for entry in entries),
        "translation_witness": translation,
        "translation_gap": len(entries) - translation,
    }
