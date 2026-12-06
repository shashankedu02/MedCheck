"""Capture guidance: deterministic checks on an uploaded photo that explain, before a scan, why it may not be readable.

Advice only. Nothing here blocks a scan, changes a status, touches OCR or matching, or stores anything. The photo is measured in
memory and the numbers are discarded. Thresholds are in `config.py`, labelled UNCALIBRATED: they were chosen on synthetic
images, not on labelled photographs, so a warning is a hint and its absence is not a promise that the photo will be readable.
"""
from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np
from PIL import Image

from . import config


@dataclass(frozen=True)
class CaptureAdvice:
    code: str  # stable identifier
    message: str  # plain advice shown to the user


ADVICE = {
    "low_resolution": "The photo is small. Move closer so the batch line fills more of the frame, or use a higher-resolution camera setting.",
    "blurred": "The photo looks blurred. Hold the phone steady, let it focus on the printed line, and take the photo again.",
    "glare": "Part of the photo is washed out by glare. Tilt the pack away from the light or move to softer light so the printed line is not shiny.",
    "dark": "The photo looks dark. Take it in better light; the printed line must be clearly visible.",
}
GENERAL = "Also check that the photo shows the face of the pack that carries the 'B.No.' or 'Batch No.' line, uncut by the frame."


def measure(image: Image.Image) -> dict[str, float]:
    """The raw numbers behind the advice (exposed for tests and for recording evaluations)."""
    gray = np.asarray(image.convert("L"))
    scale = config.CAPTURE_ADVICE_LONG_SIDE / max(gray.shape)
    if scale < 1:
        gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    return {
        "laplacian_variance": float(cv2.Laplacian(gray, cv2.CV_64F).var()),
        "glare_fraction": float((gray >= config.CAPTURE_GLARE_PIXEL_VALUE).mean()),
        "mean_brightness": float(gray.mean()),
        "short_side": float(min(image.size)),
    }


def assess(image: Image.Image) -> tuple[CaptureAdvice, ...]:
    """Advice for this photo, in a fixed order. Empty when no check fires."""
    m = measure(image)
    codes: list[str] = []
    if m["short_side"] < config.CAPTURE_MIN_SIDE_ADVISED:
        codes.append("low_resolution")
    if m["laplacian_variance"] < config.CAPTURE_BLUR_LAPLACIAN_MIN:
        codes.append("blurred")
    if m["glare_fraction"] > config.CAPTURE_GLARE_FRACTION_MAX:
        codes.append("glare")
    if m["mean_brightness"] < config.CAPTURE_DARK_MEAN_MAX:
        codes.append("dark")
    return tuple(CaptureAdvice(c, ADVICE[c]) for c in codes)
