"""#4866: a nyelvi szótár-generátor idempotens, és nem párosít írásjel-eltérően."""

from __future__ import annotations

import importlib.util
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

_GYOKER = Path(__file__).resolve().parents[1]
_I18N = _GYOKER / "src" / "picasapy" / "app" / "i18n"
_spec = importlib.util.spec_from_file_location(
    "build_i18n_dictionaries_4866", _GYOKER / "scripts" / "build_i18n_dictionaries.py"
)
gen = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gen)


def _ts(language: str, messages: list[tuple[str, str | None, str | None]]) -> str:
    """Minimális Qt TS: (forrás, extracomment, fordítás); None fordítás = unfinished."""
    rows = []
    for source, extra, translation in messages:
        comment = f"<extracomment>{extra}</extracomment>" if extra else ""
        if translation is None:
            tr = '<translation type="unfinished" />'
        else:
            tr = f"<translation>{translation}</translation>"
        rows.append(f"<message><source>{source}</source>{comment}{tr}</message>")
    return (
        '<?xml version="1.0" encoding="utf-8"?>'
        f'<TS version="2.1" language="{language}"><context><name>Ctx</name>'
        + "".join(rows)
        + "</context></TS>"
    )


def _referencia(root: Path, hu: dict[str, str], de: dict[str, str]) -> Path:
    for code in gen._REFERENCE_LANGUAGES:
        (root / code).mkdir(parents=True)
    for code, texts in (("enUS", hu), ("de", de)):
        items = "".join(
            f'<stringres id="{k}"><xmbtext>{v}</xmbtext></stringres>' for k, v in texts.items()
        )
        (root / code / "p.xml").write_text(f"<resources>{items}</resources>", encoding="utf-8")
    return root


def _referencia_minden_nyelv(root: Path, hu: dict[str, str], target: dict[str, str]) -> Path:
    for code in gen._REFERENCE_LANGUAGES:
        folder = root / code
        folder.mkdir(parents=True)
        texts = hu if code == "enUS" else target
        items = "".join(
            f'<stringres id="{key}"><xmbtext>{value}</xmbtext></stringres>'
            for key, value in texts.items()
        )
        (folder / "p.xml").write_text(f"<resources>{items}</resources>", encoding="utf-8")
    return root


def _futtat(tmp_path: Path, hu_ts: str, de_ts: str | None, hu_ref, de_ref) -> Path:
    refs = _referencia(tmp_path / "ref", hu_ref, de_ref)
    out = tmp_path / "out"
    out.mkdir()
    (out / "picasapy_en.ts").write_text(hu_ts, encoding="utf-8")
    if de_ts is not None:
        (out / "picasapy_de.ts").write_text(de_ts, encoding="utf-8")
    gen.build_dictionaries(refs, out, compile_qm=False)
    return out


def _messages(path: Path) -> dict[str, ET.Element]:
    root = ET.parse(path).getroot()
    return {m.findtext("source"): m for m in root.iter("message")}


def _tr(message: ET.Element) -> tuple[str | None, str | None]:
    t = message.find("translation")
    return t.get("type"), t.text


def test_egyertelmu_kulcs_alapjan_minden_nyelv_kitoltodik_azonos_magyar_szovegnel(tmp_path):
    key = "p:window_close"
    english = _ts(
        "en_US",
        [("Close", f"picasapy-origin: picasa\npicasapy-origin-key: {key}", "Close")],
    )
    refs = _referencia_minden_nyelv(
        tmp_path / "ref",
        {"window_close": "Close", "toolbar_close": "Close"},
        {"window_close": "Fenster schließen", "toolbar_close": "Leiste schließen"},
    )
    out = tmp_path / "out"
    out.mkdir()
    (out / "picasapy_en.ts").write_text(english, encoding="utf-8")

    gen.build_dictionaries(refs, out, compile_qm=False)

    for reference_code in gen._REFERENCE_LANGUAGES:
        app_code = gen._APP_CODE[reference_code]
        message = _messages(out / f"picasapy_{app_code}.ts")["Close"]
        expected = "Close" if app_code == "en" else "Fenster schließen"
        assert _tr(message) == (None, expected), app_code
        assert message.findtext("extracomment") == (
            f"picasapy-origin: picasa\npicasapy-origin-key: {key}"
        ), app_code


def test_hianyzik_a_pontos_nyelvi_kulcs_nem_hasznal_masik_szovegegyezo_sort(tmp_path):
    key = "p:window_close"
    english = _ts(
        "en_US",
        [("Close", f"picasapy-origin: picasa\npicasapy-origin-key: {key}", "Close")],
    )
    refs = _referencia(
        tmp_path / "ref",
        {"window_close": "Close instead", "toolbar_close": "Close"},
        {"toolbar_close": "Leiste schließen"},
    )
    out = tmp_path / "out"
    out.mkdir()
    (out / "picasapy_en.ts").write_text(english, encoding="utf-8")

    gen.build_dictionaries(refs, out, compile_qm=False)

    message = _messages(out / "picasapy_de.ts")["Close"]
    assert _tr(message) == ("unfinished", None)


def test_kulonbozo_irasjelu_elem_nem_parosodik_automatikusan(tmp_path):
    english = _ts("en_US", [("Files...", None, "Files..."), ("Plain", None, "Plain")])
    out = _futtat(
        tmp_path, english, None,
        {"p:menu": "Files...", "p:label": "Files:", "p:home": "Plain."},
        {"p:menu": "Dateien...", "p:label": "Dateien:", "p:home": "Startseite."},
    )
    de = _messages(out / "picasapy_de.ts")
    # „Files..." két jelölt közül csak a „..." maradhat: pontosan az `p:menu`.
    assert _tr(de["Files..."]) == (None, "Dateien...")
    # a hiányzó vs. kiírt írásjel párosítása a #4313 szerint megmarad
    assert _tr(de["Plain"]) == (None, "Startseite.")


def test_csak_eltero_irasjelu_jelolt_eseten_unfinished(tmp_path):
    english = _ts("en_US", [("Files...", None, "Files...")])
    out = _futtat(tmp_path, english, None, {"p:label": "Files:"}, {"p:label": "Dateien:"})
    de = _messages(out / "picasapy_de.ts")
    assert _tr(de["Files..."])[0] == "unfinished"


def test_meglevo_hivatalos_fordítas_es_jelolo_valtozatlan(tmp_path):
    english = _ts("en_US", [("Original Size", "picasapy-origin: picasa\npicasapy-origin-key: p:x", "Original Size")])
    de = _ts(
        "de_DE",
        [("Original Size", "picasapy-origin: picasa\npicasapy-origin-key: p:x", "Originalgröße")],
    )
    # A már meglévő fordítást az alapkatalógus szövegétől függetlenül megőrzi.
    out = _futtat(tmp_path, english, de, {"p:y": "Something else"}, {"p:y": "Etwas"})
    message = _messages(out / "picasapy_de.ts")["Original Size"]
    assert _tr(message) == (None, "Originalgröße")
    assert message.findtext("extracomment") == (
        "picasapy-origin: picasa\npicasapy-origin-key: p:x"
    )


def test_magyar_jelolo_nem_ir_at_de_a_jelolo_nelkulit_kitolti(tmp_path):
    english = _ts(
        "en_US",
        [
            ("Kept", "picasapy-origin: picasa\npicasapy-origin-key: p:regi", "Kept"),
            ("Fresh", None, "Fresh"),
        ],
    )
    out = _futtat(tmp_path, english, None, {"p:a": "Fresh"}, {"p:a": "Frisch"})
    en_out = _messages(out / "picasapy_en.ts")
    assert en_out["Kept"].findtext("extracomment") == (
        "picasapy-origin: picasa\npicasapy-origin-key: p:regi"
    )
    assert en_out["Fresh"].findtext("extracomment") == (
        "picasapy-origin: picasa\npicasapy-origin-key: p:p:a"
    )


def test_hianyzo_uzenet_bekerul_a_megszunt_kiesik_az_unfinished_ujraszamolodik(tmp_path):
    english = _ts("en_US", [("New", None, "New"), ("Todo", None, "Todo")])
    de = _ts(
        "de_DE",
        [
            ("Gone", "picasapy-origin: picasa", "Weg"),
            ("Todo", "picasapy-origin: picasapy", None),
        ],
    )
    out = _futtat(
        tmp_path, english, de, {"p:n": "New", "p:t": "Todo"}, {"p:n": "Neu", "p:t": "Aufgabe"}
    )
    de_out = _messages(out / "picasapy_de.ts")
    assert "Gone" not in de_out
    assert _tr(de_out["New"]) == (None, "Neu")
    assert _tr(de_out["Todo"]) == (None, "Aufgabe")


def test_ket_futas_azonos_es_a_kitoltott_sor_nem_valtozik(tmp_path):
    jelolo = "picasapy-origin: picasa\npicasapy-origin-key: p:regi"
    english = _ts(
        "en_US",
        [
            ("Kept", jelolo, "Kept"),
            ("Todo", None, "Todo"),
            ("New", None, "New"),
            ("Dup", None, "Dup"),
            ("Dup", None, "Dup"),
            ("Files...", None, "Files…"),
            ("Dot", None, "Dot."),
        ],
    )
    de = _ts(
        "de_DE",
        [
            ("Kept", jelolo, "Behalten"),
            ("Todo", "picasapy-origin: picasapy", None),
            ("Dup", "picasapy-origin: picasapy", "Erste"),
            ("Dup", "picasapy-origin: picasapy", "Zweite"),
        ],
    )
    en_ref = {"p:t": "Todo", "p:n": "New", "p:m": "Files…", "p:l": "Files:", "p:d": "Dot...", "p:i": "Dup"}
    de_ref = {"p:t": "Aufgabe", "p:n": "Neu", "p:m": "Dateien…", "p:l": "Dateien:", "p:d": "Punkt...", "p:i": "Wiederholt"}
    out = _futtat(tmp_path, english, de, en_ref, de_ref)
    first = {p.name: p.read_bytes() for p in out.glob("*.ts")}
    gen.build_dictionaries(tmp_path / "ref", out, compile_qm=False)
    assert {p.name: p.read_bytes() for p in out.glob("*.ts")} == first
    de_out = ET.parse(out / "picasapy_de.ts").getroot()
    rows = [m for m in de_out.iter("message") if m.findtext("source") == "Dup"]
    assert [_tr(m)[1] for m in rows] == ["Erste", "Zweite"]
    msgs = _messages(out / "picasapy_de.ts")
    assert _tr(msgs["Kept"]) == (None, "Behalten")
    assert _tr(msgs["Todo"]) == (None, "Aufgabe")
    assert _tr(msgs["New"]) == (None, "Neu")
    assert _tr(msgs["Files..."]) == (None, "Dateien…")
    # „.” és „...” külön osztály: a „Dot.” nem párosul a „Dot...”-tal
    assert _tr(msgs["Dot"])[0] == "unfinished"


def test_comment_kulonbozteti_meg_az_azonos_forrasu_sorokat(tmp_path):
    def rows(items):
        return "".join(
            f"<message><source>Same</source><comment>{c}</comment>"
            f"<translation>{t}</translation></message>"
            for c, t in items
        )

    def doc(lang, items):
        return (
            f'<?xml version="1.0" encoding="utf-8"?><TS version="2.1" language="{lang}">'
            f"<context><name>Ctx</name>{rows(items)}</context></TS>"
        )

    english = doc("en_US", [("a", "One"), ("mid", "Between"), ("b", "Two")])
    de = doc("de_DE", [("a", "Eins"), ("b", "Zwei")])
    out = _futtat(tmp_path, english, de, {"p:x": "Same"}, {"p:x": "Eins"})
    got = {
        m.findtext("comment"): _tr(m)
        for m in ET.parse(out / "picasapy_de.ts").getroot().iter("message")
    }
    assert got["a"] == (None, "Eins")
    assert got["b"] == (None, "Zwei")
