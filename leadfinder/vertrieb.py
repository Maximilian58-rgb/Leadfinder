"""Vertriebs-Modus: nur Betriebe mit KEINER, KAPUTTER, ALTER oder SCHLECHTER Website –
und nur, wenn eine (zustellbare) E-Mail-Adresse gefunden wurde.

    python -m leadfinder.vertrieb --osm-datei daten/koln.osm.pbf
    python -m leadfinder.vertrieb --regionen rhein-sieg bonn koeln

Ergebnis: ergebnisse_vertrieb/email_leads.xlsx + serienmail.csv
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from . import categories, regions
from . import email_check as ec
from . import website_check as wc
from .models import Lead

STATUS_VERALTET = "Veraltete Website"
ZIEL_STATUS = [wc.STATUS_KEINE, wc.STATUS_SOCIAL, wc.STATUS_KAPUTT, wc.STATUS_SCHLECHT,
               STATUS_VERALTET]
STATUS_TEXT = {
    wc.STATUS_KEINE: "Keine eigene Website gefunden (nur Eintrag in Karten/Verzeichnissen).",
    wc.STATUS_SOCIAL: "Nur ein Facebook-/Instagram-Profil oder Verzeichniseintrag.",
    wc.STATUS_KAPUTT: "Website nicht erreichbar, Fehlerseite, Baustelle oder geparkte Domain.",
    wc.STATUS_SCHLECHT: "Website vorhanden, aber stark veraltet / viele technische Mängel.",
    STATUS_VERALTET: "Website funktioniert, ist aber sichtbar in die Jahre gekommen "
                     "(z. B. nicht mobil, kein HTTPS, Copyright-Jahr alt).",
}
STATUS_FARBE = {
    wc.STATUS_KEINE: "C6EFCE", wc.STATUS_SOCIAL: "DDEBF7", wc.STATUS_KAPUTT: "FFEB9C",
    wc.STATUS_SCHLECHT: "FCE4D6", STATUS_VERALTET: "FFF2CC",
}
# Mängel, die eine Website "alt" machen (nicht nur SEO-Kleinkram)
ALT_STARK = ("Kein HTTPS", "Nicht mobil", "Veraltete Frames", "Flash", "Tabellen-Layout",
             "Kostenlose Baukasten")
ALT_SCHWACH = ("Veraltetes HTML", "Sehr alte jQuery", "Veralteter Generator")
AUFHAENGER_PRIO = ("Nicht erreichbar", "Fehlerseite", "Platzhalter", "Nicht mobil", "Kein HTTPS",
                   "Copyright-Jahr", "Kein Impressum", "Keine Datenschutz", "Veraltete Frames",
                   "Flash", "Veraltetes HTML", "Tabellen-Layout", "Kostenlose Baukasten",
                   "Langsam", "Sehr wenig Inhalt", "Veralteter Generator", "Sehr alte jQuery")


def _copyright_alter(maengel: list[str]) -> int:
    for m in maengel:
        hit = re.search(r"Copyright-Jahr (\d{4})", m)
        if hit:
            from datetime import date
            return date.today().year - int(hit.group(1))
    return 0


def vertriebs_status(l: Lead) -> str | None:
    """Status für den Vertrieb oder None, wenn der Betrieb kein Ziel ist."""
    if l.website_status in (wc.STATUS_KEINE, wc.STATUS_SOCIAL, wc.STATUS_SCHLECHT):
        return l.website_status
    if l.website_status == wc.STATUS_KAPUTT:
        return l.website_status
    if l.website_status == wc.STATUS_MITTEL:
        if any("Nicht automatisch prüfbar" in m for m in l.website_maengel):
            return None
        stark = any(m.startswith(ALT_STARK) for m in l.website_maengel)
        schwach = sum(1 for m in l.website_maengel if m.startswith(ALT_SCHWACH))
        if stark or schwach >= 2 or _copyright_alter(l.website_maengel) >= 4:
            return STATUS_VERALTET
    return None


def aufhaenger(l: Lead, status: str) -> str:
    if status == wc.STATUS_KEINE:
        return "Keine eigene Website gefunden"
    if status == wc.STATUS_SOCIAL:
        return l.website_maengel[0] if l.website_maengel else "Nur Social-Media-Profil"
    sortiert = sorted(
        l.website_maengel,
        key=lambda m: next((i for i, p in enumerate(AUFHAENGER_PRIO) if m.startswith(p)), 99))
    return "; ".join(sortiert[:3])


def filtere(leads: list[Lead], mx: dict[str, bool | None]) -> list[tuple[Lead, str, str, str]]:
    """-> Liste (Lead, Vertriebs-Status, E-Mail-Typ, Mailserver-Hinweis)."""
    # Adressen, die bei vielen verschiedenen Betrieben auftauchen = Agentur/Plattform
    nutzung = Counter(l.email.lower() for l in leads if l.email)
    raus: list[tuple[Lead, str, str, str]] = []
    for l in leads:
        status = vertriebs_status(l)
        if not status or not l.email:
            continue
        if re.search(r"\be\.\s?V\.|\bVerein\b|Förderverein|Sportverein", l.name):
            continue  # Vereine sind keine Kunden
        l.email = l.email.strip().lower()
        if not ec.syntax_ok(l.email) or nutzung[l.email] >= 3:
            continue
        ok = mx.get(ec.domain(l.email))
        if ok is False:
            continue  # Domain nimmt keine Mails an -> würde zurückkommen
        hinweis = "ok" if ok else "nicht geprüft"
        raus.append((l, status, ec.typ(l.email, l.final_url or l.website), hinweis))
    # pro E-Mail nur einen Eintrag (bester Score)
    beste: dict[str, tuple[Lead, str, str, str]] = {}
    for t in raus:
        alt = beste.get(t[0].email)
        if not alt or t[0].lead_score > alt[0].lead_score:
            beste[t[0].email] = t
    return sorted(beste.values(), key=lambda t: (ZIEL_STATUS.index(t[1]), -t[0].lead_score,
                                                 t[0].ort.lower(), t[0].name.lower()))


SPALTEN = [("Unternehmen", 40), ("Ansprechpartner", 24), ("E-Mail", 34), ("E-Mail-Typ", 20),
           ("Telefon", 18), ("Straße", 28), ("PLZ", 7), ("Ort", 18), ("Branche", 28),
           ("Website-Status", 24), ("Website", 32), ("Aufhänger für die E-Mail", 60),
           ("Einfachheit (1-10)", 10), ("Lead-Score", 9), ("Mailserver", 11)]
KOPF = PatternFill("solid", fgColor="1F4E78")
WEISS = Font(bold=True, color="FFFFFF")


def _kopf(ws, spalten: list[tuple[str, int]], hoehe: int = 30) -> None:
    ws.append([s for s, _ in spalten])
    for c, (_, b) in enumerate(spalten, 1):
        ws.column_dimensions[get_column_letter(c)].width = b
        z = ws.cell(1, c)
        z.font, z.fill = WEISS, KOPF
        z.alignment = Alignment(vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = hoehe


def exportiere(treffer, ordner: Path, gebiet: str) -> tuple[Path, Path]:
    ordner.mkdir(parents=True, exist_ok=True)
    wb = Workbook()

    # --- Blatt 1: Übersicht ---
    ue = wb.active
    ue.title = "Übersicht"
    ue["A1"] = "E-Mail-Leads: Betriebe ohne oder mit alter/schlechter Website"
    ue["A1"].font = Font(bold=True, size=14, color="1F4E78")
    ue["A2"] = f"Gebiet: {gebiet}"
    ue["A3"] = (f"{len(treffer)} Betriebe – alle mit E-Mail-Adresse, Mailserver geprüft, "
                "Filialketten und Duplikate entfernt.")
    zeile = 5
    ue.cell(zeile, 1, "Website-Status").font = Font(bold=True)
    ue.cell(zeile, 2, "Anzahl").font = Font(bold=True)
    ue.cell(zeile, 3, "Bedeutung").font = Font(bold=True)
    st = Counter(t[1] for t in treffer)
    for s in ZIEL_STATUS:
        zeile += 1
        ue.cell(zeile, 1, s).fill = PatternFill("solid", fgColor=STATUS_FARBE[s])
        ue.cell(zeile, 2, st[s])
        ue.cell(zeile, 3, STATUS_TEXT[s])
    zeile += 2
    ue.cell(zeile, 1, "Branche").font = Font(bold=True)
    ue.cell(zeile, 2, "Anzahl").font = Font(bold=True)
    ue.cell(zeile, 3, "Einfachheit (1-10)").font = Font(bold=True)
    br = Counter(t[0].kategorie for t in treffer)
    ein = {t[0].kategorie: t[0].einfachheit for t in treffer}
    for name, n in sorted(br.items(), key=lambda x: (-ein[x[0]], -x[1])):
        zeile += 1
        ue.cell(zeile, 1, name)
        ue.cell(zeile, 2, n)
        ue.cell(zeile, 3, ein[name])
    zeile += 2
    ue.cell(zeile, 1, "Ort").font = Font(bold=True)
    ue.cell(zeile, 2, "Anzahl").font = Font(bold=True)
    for name, n in Counter(t[0].ort or "–" for t in treffer).most_common():
        zeile += 1
        ue.cell(zeile, 1, name)
        ue.cell(zeile, 2, n)
    ue.column_dimensions["A"].width = 48
    ue.column_dimensions["B"].width = 10
    ue.column_dimensions["C"].width = 90

    # --- Blatt 2: alle Leads ---
    ws = wb.create_sheet("E-Mail-Leads")
    _kopf(ws, SPALTEN)
    linie = Border(right=Side(style="medium", color="1F4E78"))
    for l, status, typ, mxh in treffer:
        ws.append([l.name, l.ansprechpartner, l.email, typ, l.telefon, l.strasse, l.plz, l.ort,
                   l.kategorie, status, l.final_url or l.website, aufhaenger(l, status),
                   l.einfachheit, l.lead_score, mxh])
        r = ws.max_row
        ws.cell(r, 1).font = Font(bold=True)
        ws.cell(r, 1).border = linie
        ws.cell(r, 10).fill = PatternFill("solid", fgColor=STATUS_FARBE[status])
        ws.cell(r, 3).hyperlink = "mailto:" + l.email
        if l.telefon:
            ws.cell(r, 5).hyperlink = "tel:" + "".join(c for c in l.telefon
                                                       if c.isdigit() or c == "+")
        web = l.final_url or l.website
        if web:
            ws.cell(r, 11).hyperlink = wc.normalisiere_url(web)
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions

    # --- je ein Blatt pro Website-Status ---
    gruppen: dict[str, list] = defaultdict(list)
    for t in treffer:
        gruppen[t[1]].append(t)
    for s in ZIEL_STATUS:
        if not gruppen[s]:
            continue
        w = wb.create_sheet(s.replace("/", "-")[:31])
        _kopf(w, SPALTEN)
        for l, status, typ, mxh in gruppen[s]:
            w.append([l.name, l.ansprechpartner, l.email, typ, l.telefon, l.strasse, l.plz,
                      l.ort, l.kategorie, status, l.final_url or l.website,
                      aufhaenger(l, status), l.einfachheit, l.lead_score, mxh])
            w.cell(w.max_row, 1).font = Font(bold=True)
            w.cell(w.max_row, 3).hyperlink = "mailto:" + l.email
        w.freeze_panes = "B2"
        w.auto_filter.ref = w.dimensions

    xlsx = ordner / "email_leads.xlsx"
    wb.save(xlsx)

    # --- CSV für Serienmail-Tools ---
    csv_pfad = ordner / "serienmail.csv"
    with csv_pfad.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["email", "unternehmen", "ansprechpartner", "anrede", "ort", "branche",
                    "website", "website_status", "aufhaenger"])
        for l, status, typ, mxh in treffer:
            anrede = (f"Guten Tag {l.ansprechpartner}" if l.ansprechpartner
                      else "Sehr geehrte Damen und Herren")
            w.writerow([l.email, l.name, l.ansprechpartner, anrede, l.ort, l.kategorie,
                        l.final_url or l.website, status, aufhaenger(l, status)])
    return xlsx, csv_pfad


def main(argv: list[str] | None = None) -> int:
    from .__main__ import sammle
    p = argparse.ArgumentParser(prog="leadfinder.vertrieb", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--quelle", choices=["osm", "google", "beide"], default="osm")
    p.add_argument("--osm-datei", help="Lokale .osm.pbf-Datei statt Overpass-API")
    p.add_argument("--regionen", nargs="+", default=regions.UMGEBUNG,
                   help=f"Standard: {' '.join(regions.UMGEBUNG)}")
    p.add_argument("--kategorien", nargs="+", help="Standard: alle")
    p.add_argument("--ausgabe", default="ergebnisse_vertrieb")
    p.add_argument("--threads", type=int, default=32)
    a = p.parse_args(argv)

    regs = regions.auswahl(a.regionen)
    ordner = Path(a.ausgabe)
    ordner.mkdir(parents=True, exist_ok=True)
    leads = sammle(regs, categories.auswahl(a.kategorien), ordner, quelle=a.quelle,
                   osm_datei=a.osm_datei, threads=a.threads)

    kandidaten = [l for l in leads if l.email and vertriebs_status(l)]
    mx = ec.pruefe_domains({ec.domain(l.email) for l in kandidaten},
                           ordner / "mx_cache.json", threads=16)
    treffer = filtere(leads, mx)
    gebiet = ", ".join(r.name for r in regs)
    xlsx, csv_pfad = exportiere(treffer, ordner, gebiet)

    st = Counter(t[1] for t in treffer)
    print(f"\n{len(treffer)} E-Mail-Leads (von {len(leads)} Betrieben):")
    for s in ZIEL_STATUS:
        print(f"  {s:<32} {st[s]:>5}")
    print(f"  {'mit Ansprechpartner':<32} {sum(1 for t in treffer if t[0].ansprechpartner):>5}")
    print(f"\nExcel: {xlsx}\nCSV:   {csv_pfad}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
