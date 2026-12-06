"""Read-aloud text for a finished result. Pure functions: nothing here decides, scores or rewords a decision.

The spoken string is assembled from the same strings the screen shows (headline, explanation, batch, dataset period, action
check, caveats) in the same order, so what is heard is what is displayed. Only the batch number is changed, and only by
spelling it out character by character so look-alike characters (letter O / zero, letter I / one) cannot be misheard.
"""
from __future__ import annotations

from medcheck.models import Status

_DIGITS = {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven", "8": "eight", "9": "nine"}
_SYMBOLS = {"-": "dash", "/": "slash", ".": "dot", " ": "space", "_": "underscore", "(": "open bracket", ")": "close bracket"}


def spell(batch: str) -> str:
    """'HLAS50019' -> 'letter H, letter L, letter A, letter S, five, zero, zero, one, nine'. Case is kept in the letter name."""
    out: list[str] = []
    for ch in batch:
        if ch in _DIGITS:
            out.append(_DIGITS[ch])
        elif ch.isalpha():
            out.append(f"letter {ch}")
        else:
            out.append(_SYMBOLS.get(ch, "symbol"))
    return ", ".join(out)


def _decision_parts(result, period: str, photo_batch_prefix: str) -> list[str]:
    d = result.decision
    parts: list[str] = []
    if result.rejection is not None:
        return ["This photo could not be used.", result.rejection.message]
    if d is None:
        return parts
    parts += [d.headline, d.explanation]
    if not d.is_system_error:
        if d.batch_as_read:
            parts.append(f"{photo_batch_prefix}: {spell(d.batch_as_read)}.")
        parts.append(f"Checked against: {period} CDSCO NSQ list only.")
        if d.status is Status.ALERT_FOUND and d.action_check:
            parts += ["Check before acting.", d.action_check]
    parts += list(d.caveats)
    return parts


def spoken_text(result, period: str) -> str:
    """Everything the status area shows, in order, as plain sentences. Empty string when there is nothing to say."""
    parts: list[str] = []
    photo = getattr(result, "preserved_photo_alert", None)
    if photo is not None and photo.decision is not None:
        parts += ["Alert found for the batch read from the photo.", result.preserved_photo_alert_text(period)]
        parts.append(f"Batch read from the photo: {spell(photo.decision.batch_as_read or '')}.")
    parts += _decision_parts(result, period, "Batch checked")
    return " ".join(p.strip() for p in parts if p and p.strip())


def script() -> str:
    from pathlib import Path

    return (Path(__file__).parent / "assets" / "speech.js").read_text(encoding="utf-8")


def render_read_aloud(result, period: str) -> None:
    """Mount the button. The component receives only the text the screen already shows; it stays in the browser."""
    import functools

    import streamlit as st

    component = _component(st, functools)
    component(data={"text": spoken_text(result, period)}, height=1)


_cache: dict = {}


def _component(st, functools):  # registered once per server process, like the stage component
    if "c" not in _cache:
        _cache["c"] = st.components.v2.component("medcheck_speech", html="", js=script())
    return _cache["c"]
