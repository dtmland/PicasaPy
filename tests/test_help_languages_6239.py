"""#6239: a beépített súgó kizárólag az angol tartalmat használja."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

from PySide6.QtCore import Property

from picasapy.app.help_controller import HelpMixin
from picasapy.help_content import (
    fejezetek,
    fejezet_szovege,
    hivatkozas_celja,
)


_TRANSLATED = {
    "faq.md",
    "getting-started.md",
    "index.md",
    "features/adatbazis.md",
    "features/ajandek-cd.md",
    "features/beallitasok.md",
    "features/billentyuk.md",
    "features/biztonsagi-mentes.md",
    "features/csillag-felirat-cimke.md",
    "features/csoportos-szerkesztes.md",
    "features/duplikatumok.md",
    "features/effektek.md",
    "features/email.md",
    "features/exportalas.md",
    "features/fajlmuveletek.md",
    "features/google-fotok.md",
    "features/hatterkep.md",
    "features/helyek.md",
    "features/importalas.md",
    "features/kepernyovedo.md",
    "features/kereses.md",
    "features/kollazs.md",
    "features/mappakezelo.md",
    "features/meg-nem-erheto-el.md",
    "features/mentes.md",
    "features/mozgofilm.md",
    "features/nyomtatas.md",
    "features/nezegetes.md",
    "features/szerkeszto.md",
    "features/emberek.md",
    "features/poszter.md",
    "features/sugo.md",
    "features/utlevelkep.md",
    "changelog-user.md",
    "features/konyvtar.md",
}
_MISSING: set[str] = set()
_SUGO = Path(__file__).parents[1] / "src/picasapy/help"
_TS = Path(__file__).parents[1] / "src/picasapy/app/i18n/picasapy_en.ts"


class _EnglishHelp(HelpMixin):
    @Property(str, constant=True)
    def language(self) -> str:
        return "en"


def _normalise(text: str) -> str:
    return " ".join(text.replace("&", "").split())


def test_english_and_hungarian_help_have_the_same_complete_chapter_list():
    expected = set(fejezetek())
    assert expected == _TRANSLATED, f"angol súgólapok eltérése: {sorted(expected ^ _TRANSLATED)}"
    for language in ("en", "de", "fr"):
        assert set(fejezetek(language=language)) == expected


def test_english_ui_gets_english_text_and_never_falls_back_to_hungarian():
    help_controller = _EnglishHelp()
    text = help_controller.helpTopicText("index.md")
    assert "PicasaPy Help" in text
    assert "PicasaPy súgó" not in text
    assert "Folders" in help_controller.helpTopicText("features/konyvtar.md")
    assert help_controller.helpSearch("internet")
    assert fejezet_szovege("index.md", language="de") == text


def test_translated_pages_are_not_served_from_the_hungarian_tree():
    for chapter in sorted(_TRANSLATED):
        english = fejezet_szovege(chapter, language="en")
        assert english
        assert fejezet_szovege(chapter, language="fr") == english
        assert fejezet_szovege(chapter, language="de") == english
        visible_text = re.sub(r"\]\([^)]*\)", "](...)", english)
        assert not re.search(
            r"\b(súgó|mappák|beállítások|nézőben|képek|adatbázis|nyomtatás|"
            r"igazságforrás|felirat|töröld)\b",
            visible_text,
            re.I,
        ), chapter


def test_translated_pages_keep_the_hungarian_link_targets_and_resolve_in_english():
    for chapter in sorted(_TRANSLATED):
        english = fejezet_szovege(chapter, language="en") or ""
        english_links = re.findall(r"\[[^\]]*\]\(([^)]+)\)", english)
        for target in english_links:
            if target in _TRANSLATED:
                assert hivatkozas_celja(chapter, target, language="en") == target
                assert hivatkozas_celja(chapter, target, language="fr") == target


def test_english_bold_ui_names_match_original_picasa_sources():
    root = ET.parse(_TS).getroot()
    # A súgó azt a nevet idézi, amit a felhasználó az angol felületen lát: a .ts
    # <source> szövegét (a Picasa eredetijét, illetve a márkanévre átírt alakot).
    sources = {_normalise(message.findtext("source", "")) for message in root.iter("message")}
    bold_names = set()
    for chapter in _TRANSLATED:
        text = (_SUGO / chapter).read_text(encoding="utf-8")
        bold_names.update(_normalise(match) for match in re.findall(r"\*\*(.+?)\*\*", text, re.S))
    missing = sorted(name for name in bold_names if name not in sources)
    assert not missing, f"nincs eredeti Picasa-forrás a félkövér felületi névhez: {missing}"
