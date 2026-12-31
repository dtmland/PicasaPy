"""The #6340 update help is available in the English help tree."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1] / "src" / "picasapy" / "help"


def test_frissitesi_sugo_leirja_az_ellenorzest_a_jelzest_es_a_platformokat():
    content = (ROOT / "features" / "beallitasok.md").read_text(encoding="utf-8")

    assert "30 seconds" in content
    assert "GitHub" in content
    assert "SHA256SUMS" in content
    assert ".deb" in content and "pip" in content
    assert not (ROOT / "en").exists()
