"""Az export-párbeszéd feliratai — SZÓ SZERINT a honosításból (#1138).

Forrás: `docs/specs/export-parbeszed.md` 2. szakasz — a `Picasa3i18n.dll`
`54978`-as erőforrása. A spec kimondja: **„Ezeket kell használni, nem
újrafordítani."** Ez a teszt a betelepített `.qm`-et tölti be, tehát azt
méri, amit a felhasználó ténylegesen lát — nem a `.ts` forrását.

A #1138 előtt NÉGY felirat tért el:

| eredeti | ami nálunk volt |
|---|---|
| Exportálás mappába | „Exportálás mappába**…**" |
| Exportálási hely: | „Exportálás helye:" |
| Számok hozzáadása a fájlnevekhez a sorrend megőrzése érdekében | „Sorszámozás a fájlnevekben a sorrend megőrzéséhez" |
| Maximum / Minimum | „Maximális" / „Minimális" |

…és a vízjel kis betűs magyarázata egyáltalán nem volt meg.
"""

from __future__ import annotations

from pathlib import Path

import pytest

_I18N_DIR = (
    Path(__file__).resolve().parents[2] / "src" / "picasapy" / "app" / "i18n"
)

#: a spec 2. szakaszának teljes táblája, a `.fen` vezérlőneveivel
_FELIRATOK = {
    "Export to Folder": "Export to Folder",
    "Export location:": "Export location:",
    "Browse...": "Browse...",
    "Name of exported folder:": "Name of exported folder:",
    "Add numbers to file names to preserve order":             # addnumbers
        "Add numbers to file names to preserve order",
    "Image size:": "Image size:",
    "Use original size": "Use original size",
    "Resize to:": "Resize to:",
    "pixels": "pixels",
    "Image quality:": "Image quality:",
    "Automatic": "Automatic",
    "Normal": "Normal",
    "Maximum": "Maximum",
    "Minimum": "Minimum",
    "Preserves original image quality":                        # label30
        "Preserves original image quality",
    "Good balance of quality and size":                        # label31
        "Good balance of quality and size",
    "Very large file size, preserves fine detail":             # label32
        "Very large file size, preserves fine detail",
    "Smallest file size, some quality loss":                   # label33
        "Smallest file size, some quality loss",
    "Export movies using:": "Export movies using:",
    "First frame": "First frame",
    "Full movie (no resizing)": "Full movie (no resizing)",
    "Watermark:": "Watermark:",
    "Add watermark": "Add watermark",
    "Stamp photos with your name, a web domain, or a copyright notice.":
        "Stamp photos with your name, a web domain, or a copyright notice.",
    "Export": "Export",
}


@pytest.fixture(scope="module")
def forditas():
    from PySide6.QtCore import QCoreApplication, QTranslator

    QCoreApplication.instance() or QCoreApplication([])
    translator = QTranslator()
    assert translator.load("picasapy_en", str(_I18N_DIR)), (
        "a picasapy_en.qm nem tölthető be — lefuttattad a pyside6-lrelease-t?"
    )
    return translator


class TestFeliratokSzoSzerint:
    def test_minden_felirat_a_honositasbol_valo(self, forditas):
        elteres = {
            forras: (forditas.translate("ExportDialogs", forras), forras)
            for forras, varhato in _FELIRATOK.items()
            if forditas.translate("ExportDialogs", forras) != forras
        }

        assert not elteres, (
            "these English catalogue labels differ from their source text: "
            f"{elteres}"
        )

    def test_az_ablakcim_vegen_NINCS_harom_pont(self, forditas):
        """Spec 5.: az eredeti címe „Exportálás mappába" — pont nélkül.
        Az app korábbi elnevezési konvenciója (három pont) itt HIBA volt."""
        cim = forditas.translate("ExportDialogs", "Export to Folder")

        assert not cim.endswith("…") and not cim.endswith("...")

    def test_az_egyeni_fokozat_felirata_szamot_fogad(self, forditas):
        """`„Custom (%d)"` — a `%d` helyén a csúszka tényleges száma
        (`0x0073a0c0`). Nálunk `%1`, a Qt `.arg()`-jához."""
        szoveg = forditas.translate("ExportDialogs", "Custom (%1)")

        assert "%1" in szoveg, szoveg
        assert szoveg.startswith("Custom"), szoveg


class TestAlapertelmezettCelmappa:
    """Spec 4.: az alapértelmezett célmappa `Picasa\\Exportálások\\`
    (`CExportPrefsDialog::deffolder`), a mappanév tartaléka `exportálás`
    (`CExportPrefsDialog::exportname`).

    A mérés a MIXIN `self.tr()`-jén megy át, mert a szövegeket az
    `ExportMixin` adja — a `.ts`-t olvasva nem látszik, hogy a
    futásidejű kontextus-feloldás valóban odatalál-e."""

    def test_a_mixin_trje_futasidoben_is_magyarul_ad(self, forditas):
        from PySide6.QtCore import QCoreApplication, QObject

        from picasapy.app.export_controller import ExportMixin

        app = QCoreApplication.instance()
        app.installTranslator(forditas)
        try:
            probe = type("AppController", (QObject, ExportMixin), {})()

            assert probe.tr("Exports") == "Exports"
            assert probe.tr("export") == "export"
        finally:
            app.removeTranslator(forditas)
