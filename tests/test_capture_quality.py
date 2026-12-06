"""Capture guidance (medcheck/capture_quality.py): deterministic, advisory, and kept apart from every decision.

Fixtures are synthetic (text drawn on a plain background, then blurred, darkened or given a blown-out patch). They show each
check fires and a clean image stays quiet; they say nothing about how often real pack photos trigger a warning."""
from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from medcheck import capture_quality as cq
from medcheck import config

ROOT = Path(__file__).resolve().parent.parent
BANNED = re.compile(r"\b(safe|genuine|authentic\w*|counterfeit|fake|guarantee\w*)\b", re.I)


def sharp(w=1600, h=1200):
    im = Image.new("RGB", (w, h), (200, 190, 170))
    d = ImageDraw.Draw(im)
    font = ImageFont.load_default(size=70)
    for i, t in enumerate(["B.No. HLAS50019", "Mfg. 03/2026", "Exp. 02/2028"]):
        d.text((120, 200 + i * 250), t, fill=(30, 30, 30), font=font)
    return im


def codes(im):
    return [a.code for a in cq.assess(im)]


def test_clean_image_gets_no_advice():
    assert codes(sharp()) == []


def test_blur_is_flagged():
    assert codes(sharp().filter(ImageFilter.GaussianBlur(4))) == ["blurred"]


def test_glare_patch_is_flagged():
    im = sharp()
    ImageDraw.Draw(im).ellipse((300, 200, 900, 700), fill=(255, 255, 255))
    assert codes(im) == ["glare"]


def test_dark_image_is_flagged():
    assert "dark" in codes(Image.eval(sharp(), lambda v: int(v * 0.25)))


def test_small_image_is_flagged_even_if_sharp():
    small = sharp(500, 400)
    assert "low_resolution" in codes(small)


def test_resolution_does_not_change_the_blur_verdict():
    big = sharp(3200, 2400)
    assert "blurred" not in codes(big)
    assert "blurred" in codes(big.filter(ImageFilter.GaussianBlur(8)))


def test_small_glare_speck_does_not_fire():
    im = sharp()
    ImageDraw.Draw(im).rectangle((10, 10, 60, 60), fill=(255, 255, 255))
    assert "glare" not in codes(im)


def test_assess_is_deterministic_and_ordered():
    im = Image.eval(sharp(500, 400).filter(ImageFilter.GaussianBlur(4)), lambda v: int(v * 0.25))
    first = codes(im)
    assert first == codes(im)
    assert first == [c for c in ("low_resolution", "blurred", "glare", "dark") if c in first]


def test_measurements_are_plain_numbers_and_thresholds_are_in_config():
    m = cq.measure(sharp())
    assert set(m) == {"laplacian_variance", "glare_fraction", "mean_brightness", "short_side"}
    for name in ("CAPTURE_BLUR_LAPLACIAN_MIN", "CAPTURE_GLARE_FRACTION_MAX", "CAPTURE_DARK_MEAN_MAX", "CAPTURE_MIN_SIDE_ADVISED"):
        assert hasattr(config, name)
    assert "Capture guidance (UNCALIBRATED" in (ROOT / "medcheck" / "config.py").read_text(encoding="utf-8")


def test_advice_wording_makes_no_quality_or_authenticity_claims():
    for text in [*cq.ADVICE.values(), cq.GENERAL]:
        assert not BANNED.search(text), text


def test_module_is_isolated_from_decisions_ocr_and_storage():
    tree = ast.parse((ROOT / "medcheck" / "capture_quality.py").read_text(encoding="utf-8"))
    imported = {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module} | {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    assert imported <= {"__future__", "dataclasses", "cv2", "numpy", "PIL"}, imported
    source = (ROOT / "medcheck" / "capture_quality.py").read_text(encoding="utf-8")
    assert not re.search(r"\b(open\(|write|save\(|logging|print\()", source.split('"""', 2)[2])


@pytest.mark.parametrize("name", ["decision.py", "pipeline.py", "matching.py", "extraction.py"])
def test_engine_modules_do_not_use_capture_advice(name):
    assert "capture_quality" not in (ROOT / "medcheck" / name).read_text(encoding="utf-8")
