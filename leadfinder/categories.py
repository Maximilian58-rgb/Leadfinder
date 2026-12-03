"""Branchen-Kategorien mit Einfachheits-Bewertung für den Website-Bau.

`einfachheit`: 1 (aufwendig) bis 10 (sehr einfach zu erstellen).
Bewertet wird, wie schnell sich eine überzeugende Website bauen lässt:
wenige Seiten, Standard-Aufbau (Leistungen / Referenzen / Kontakt), kaum
Sonderfunktionen (Buchung, Shop, Konfigurator, viel Fachinhalt).
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Kategorie:
    key: str
    name: str
    einfachheit: int
    begruendung: str
    # OSM-Tags: Liste von (tag, wert)
    osm: tuple[tuple[str, str], ...] = ()
    # Suchbegriffe für Google Places ("<begriff> in <Ort>")
    google: tuple[str, ...] = ()


KATEGORIEN: list[Kategorie] = [
    Kategorie(
        "garten", "Gartenpflege / Garten- & Landschaftsbau", 9,
        "One-Pager mit Leistungen, Vorher/Nachher-Galerie, Einzugsgebiet, Kontakt.",
        (("craft", "gardener"), ("craft", "landscaper"), ("craft", "landscape_gardener")),
        ("Gartenpflege", "Garten- und Landschaftsbau", "Gärtner"),
    ),
    Kategorie(
        "hausmeister", "Hausmeisterservice", 9,
        "Leistungsliste + Kontaktformular, kaum Bildmaterial nötig.",
        (("craft", "caretaker"), ("office", "property_maintenance")),
        ("Hausmeisterservice",),
    ),
    Kategorie(
        "reinigung", "Gebäudereinigung", 9,
        "Standard-Leistungsseiten (Unterhalts-, Glas-, Grundreinigung), Anfrageformular.",
        (("craft", "cleaning"), ("office", "cleaning_company"), ("shop", "cleaning")),
        ("Gebäudereinigung", "Reinigungsfirma"),
    ),
    Kategorie(
        "maler", "Maler & Lackierer", 9,
        "Klassische Handwerker-Seite: Leistungen, Referenzbilder, Kontakt.",
        (("craft", "painter"),),
        ("Malerbetrieb", "Maler und Lackierer"),
    ),
    Kategorie(
        "schornstein", "Schornsteinfeger", 9,
        "Sehr wenig Inhalt: Kehrbezirk, Leistungen, Kontakt.",
        (("craft", "chimney_sweeper"),),
        ("Schornsteinfeger",),
    ),
    Kategorie(
        "fliesen", "Fliesenleger", 8,
        "Leistungen + große Bildergalerie (Bäder), sonst schlicht.",
        (("craft", "tiler"),),
        ("Fliesenleger",),
    ),
    Kategorie(
        "boden", "Bodenleger / Parkett", 8,
        "Leistungen, Materialien, Galerie, Kontakt.",
        (("craft", "floorer"), ("craft", "parquet_layer")),
        ("Bodenleger", "Parkettleger"),
    ),
    Kategorie(
        "schluessel", "Schlüsseldienst", 8,
        "One-Pager mit Notdienst-Nummer prominent, Preise, Einsatzgebiet.",
        (("craft", "locksmith"), ("shop", "locksmith")),
        ("Schlüsseldienst",),
    ),
    Kategorie(
        "glaser", "Glaserei", 8,
        "Überschaubares Leistungsspektrum, Galerie, Kontakt.",
        (("craft", "glaziery"),),
        ("Glaserei",),
    ),
    Kategorie(
        "steinmetz", "Steinmetz", 8,
        "Galerie (Grabmale, Treppen, Küchenplatten) + Kontakt.",
        (("craft", "stonemason"),),
        ("Steinmetz",),
    ),
    Kategorie(
        "polsterer", "Raumausstatter / Polsterer", 8,
        "Galerie-lastig, wenige Unterseiten.",
        (("craft", "upholsterer"), ("craft", "interior_decorator")),
        ("Raumausstatter", "Polsterei"),
    ),
    Kategorie(
        "tischler", "Schreiner / Tischler", 7,
        "Referenzprojekte (Möbel, Küchen, Treppen) brauchen gute Projektgalerie.",
        (("craft", "carpenter"), ("craft", "joiner"), ("craft", "cabinet_maker")),
        ("Schreinerei", "Tischlerei"),
    ),
    Kategorie(
        "dach", "Dachdecker / Zimmerer", 7,
        "Leistungen (Steildach, Flachdach, Solar), Referenzen, Förderhinweise.",
        (("craft", "roofer"), ("craft", "carpenter_roof")),
        ("Dachdecker", "Zimmerei"),
    ),
    Kategorie(
        "bau", "Maurer / Stuckateur / Bauunternehmen", 7,
        "Projekt-Referenzen, mehrere Leistungsbereiche.",
        (("craft", "builder"), ("craft", "bricklayer"), ("craft", "plasterer")),
        ("Bauunternehmen", "Maurer", "Stuckateur", "Trockenbau"),
    ),
    Kategorie(
        "elektro", "Elektriker", 7,
        "Mehrere Leistungsbereiche (Smart Home, PV, E-Mobilität), Notdienst.",
        (("craft", "electrician"),),
        ("Elektriker", "Elektroinstallation"),
    ),
    Kategorie(
        "metall", "Metallbau / Schlosserei", 7,
        "Referenzgalerie (Geländer, Tore, Treppen), Kontakt.",
        (("craft", "metal_construction"), ("craft", "blacksmith")),
        ("Metallbau", "Schlosserei"),
    ),
    Kategorie(
        "fenster", "Fenster / Rollläden / Sonnenschutz", 7,
        "Produktübersichten nötig, sonst Standard.",
        (("craft", "window_construction"), ("craft", "sun_protection"), ("craft", "shutter")),
        ("Rollladenbau", "Fensterbau", "Sonnenschutz Markisen"),
    ),
    Kategorie(
        "umzug", "Umzugsunternehmen", 7,
        "Leistungen, Preisrechner optional, Anfrageformular.",
        (("office", "moving_company"), ("shop", "moving_company")),
        ("Umzugsunternehmen",),
    ),
    Kategorie(
        "lebensmittel", "Bäcker / Metzger", 6,
        "Filialen, Öffnungszeiten, Sortiment/Wochenangebote – regelmäßige Pflege.",
        (("shop", "bakery"), ("shop", "butcher"), ("craft", "bakery"), ("craft", "butcher")),
        ("Bäckerei", "Metzgerei"),
    ),
    Kategorie(
        "heizung", "Heizung / Sanitär / Klima (SHK)", 6,
        "Viele Leistungsbereiche (Bad, Heizung, Wärmepumpe), Notdienst, Förderinfos.",
        (("craft", "plumber"), ("craft", "hvac"), ("craft", "heating_engineer"),
         ("craft", "sanitary")),
        ("Heizung Sanitär", "Installateur", "Wärmepumpe Installateur"),
    ),
    Kategorie(
        "friseur", "Friseur", 6,
        "Preisliste, Team, Galerie – idealerweise Online-Terminbuchung.",
        (("shop", "hairdresser"),),
        ("Friseur",),
    ),
    Kategorie(
        "kosmetik", "Kosmetik / Nagelstudio", 6,
        "Preisliste, Behandlungen, Online-Buchung gewünscht.",
        (("shop", "beauty"),),
        ("Kosmetikstudio", "Nagelstudio"),
    ),
    Kategorie(
        "kfz", "Kfz-Werkstatt", 5,
        "Viele Leistungen, Marken, Terminbuchung, ggf. Fahrzeugbörse.",
        (("shop", "car_repair"), ("craft", "car_repair")),
        ("Autowerkstatt", "Kfz Werkstatt"),
    ),
    # --- Weitere lokale Dienstleister, Handel & Gastronomie ---
    Kategorie(
        "schneider", "Schneiderei / Änderungsschneiderei", 9,
        "Leistungen + Preise + Öffnungszeiten, sehr wenig Inhalt.",
        (("craft", "tailor"), ("craft", "dressmaker"), ("shop", "tailor")),
        ("Änderungsschneiderei",),
    ),
    Kategorie(
        "schuhmacher", "Schuhmacher / Schlüssel- & Schuhservice", 9,
        "One-Pager mit Leistungen und Öffnungszeiten.",
        (("craft", "shoemaker"), ("shop", "shoe_repair")),
        ("Schuhmacher",),
    ),
    Kategorie(
        "fotograf", "Fotograf", 8,
        "Portfolio-Galerie + Preise + Kontakt – Bilder liefert der Kunde.",
        (("craft", "photographer"), ("shop", "photo"), ("craft", "photographic_laboratory")),
        ("Fotograf", "Fotostudio"),
    ),
    Kategorie(
        "blumen", "Blumenladen / Floristik", 8,
        "Galerie (Sträuße, Hochzeit, Trauer), Öffnungszeiten, Kontakt.",
        (("shop", "florist"),),
        ("Blumenladen",),
    ),
    Kategorie(
        "tier", "Hundesalon / Tierbedarf", 8,
        "Leistungen, Preise, Terminanfrage.",
        (("shop", "pet_grooming"), ("shop", "pet"), ("amenity", "animal_boarding")),
        ("Hundesalon",),
    ),
    Kategorie(
        "fahrschule", "Fahrschule", 8,
        "Führerscheinklassen, Preise, Anmeldeformular.",
        (("amenity", "driving_school"), ("shop", "driving_school")),
        ("Fahrschule",),
    ),
    Kategorie(
        "tattoo", "Tattoo / Piercing", 7,
        "Portfolio-Galerie, Terminanfrage.",
        (("shop", "tattoo"),),
        ("Tattoo Studio",),
    ),
    Kategorie(
        "juwelier", "Goldschmied / Uhrmacher / Juwelier", 7,
        "Galerie, Reparaturservice, Öffnungszeiten.",
        (("craft", "goldsmith"), ("craft", "jeweller"), ("craft", "watchmaker"),
         ("shop", "jewelry"), ("shop", "watches")),
        ("Goldschmied", "Uhrmacher"),
    ),
    Kategorie(
        "fahrrad", "Fahrradladen / -werkstatt", 7,
        "Werkstattleistungen, Marken, Öffnungszeiten.",
        (("shop", "bicycle"),),
        ("Fahrradwerkstatt",),
    ),
    Kategorie(
        "optiker", "Optiker / Hörakustik", 7,
        "Leistungen, Marken, Terminbuchung.",
        (("shop", "optician"), ("shop", "hearing_aids")),
        ("Optiker",),
    ),
    Kategorie(
        "physio", "Physiotherapie / Massage / Podologie", 7,
        "Leistungen, Team, Kassen-/Privatinfos, Terminanfrage.",
        (("healthcare", "physiotherapist"), ("amenity", "physiotherapist"),
         ("shop", "massage"), ("healthcare", "podiatrist"), ("healthcare", "occupational_therapist"),
         ("healthcare", "speech_therapist")),
        ("Physiotherapie", "Podologie"),
    ),
    Kategorie(
        "laden", "Fachgeschäft (Einzelhandel)", 6,
        "Sortiment, Öffnungszeiten, Anfahrt – ggf. später Shop.",
        (("shop", "furniture"), ("shop", "interior_decoration"), ("shop", "gift"),
         ("shop", "toys"), ("shop", "books"), ("shop", "stationery"), ("shop", "clothes"),
         ("shop", "shoes"), ("shop", "boutique"), ("shop", "deli"), ("shop", "wine"),
         ("shop", "beverages"), ("shop", "tea"), ("shop", "coffee"), ("shop", "confectionery"),
         ("shop", "farm"), ("shop", "hardware"), ("shop", "doityourself"), ("shop", "paint"),
         ("shop", "electronics"), ("shop", "mobile_phone"), ("shop", "computer"),
         ("shop", "sewing"), ("shop", "fabric"), ("shop", "craft"), ("shop", "music"),
         ("shop", "musical_instrument"), ("shop", "second_hand"), ("shop", "antiques"),
         ("shop", "art"), ("shop", "frame"), ("shop", "bed"), ("shop", "kitchen"),
         ("shop", "bathroom_furnishing"), ("shop", "flooring"), ("shop", "curtain"),
         ("shop", "garden_centre"), ("shop", "outdoor"), ("shop", "sports")),
        ("Fachgeschäft",),
    ),
    Kategorie(
        "gastro", "Restaurant / Café / Imbiss", 6,
        "Speisekarte, Öffnungszeiten, Reservierung, Galerie.",
        (("amenity", "restaurant"), ("amenity", "cafe"), ("amenity", "fast_food"),
         ("amenity", "ice_cream"), ("amenity", "bar"), ("amenity", "pub"),
         ("amenity", "biergarten")),
        ("Restaurant", "Café"),
    ),
    Kategorie(
        "unterkunft", "Pension / Ferienwohnung / kleines Hotel", 6,
        "Zimmer, Preise, Galerie, Anfrage/Buchung.",
        (("tourism", "guest_house"), ("tourism", "apartment"), ("tourism", "hotel"),
         ("tourism", "chalet")),
        ("Pension", "Ferienwohnung"),
    ),
    Kategorie(
        "fitness", "Fitness / Yoga / Tanzschule", 6,
        "Kursplan, Preise, Probetraining-Anfrage.",
        (("leisure", "fitness_centre"), ("leisure", "dance"), ("amenity", "dancing_school"),
         ("leisure", "sports_centre")),
        ("Yoga Studio", "Tanzschule"),
    ),
    Kategorie(
        "buero", "Steuerberater / Versicherung / Immobilien / Architekt", 6,
        "Seriöser Auftritt mit Leistungen, Team, Kontakt; mehr Texte.",
        (("office", "tax_advisor"), ("office", "accountant"), ("office", "insurance"),
         ("office", "estate_agent"), ("office", "architect"), ("office", "lawyer"),
         ("office", "financial_advisor"), ("office", "notary")),
        ("Steuerberater", "Versicherungsagentur", "Immobilienmakler"),
    ),
]

KATEGORIE_BY_KEY = {k.key: k for k in KATEGORIEN}


OSM_SCHLUESSEL = ("craft", "healthcare", "shop", "office", "amenity", "tourism", "leisure")


def osm_lookup() -> dict[tuple[str, str], Kategorie]:
    out: dict[tuple[str, str], Kategorie] = {}
    for k in KATEGORIEN:
        for tag in k.osm:
            out.setdefault(tag, k)
    return out


def kategorie_fuer_tags(tags: dict) -> Kategorie | None:
    lookup = osm_lookup()
    for key in OSM_SCHLUESSEL:
        val = tags.get(key)
        if not val:
            continue
        for v in str(val).split(";"):
            k = lookup.get((key, v.strip()))
            if k:
                return k
    return None


def auswahl(keys: list[str] | None) -> list[Kategorie]:
    if not keys or keys == ["alle"]:
        return list(KATEGORIEN)
    unbekannt = [k for k in keys if k not in KATEGORIE_BY_KEY]
    if unbekannt:
        raise SystemExit(
            f"Unbekannte Kategorie(n): {', '.join(unbekannt)}. "
            f"Verfügbar: {', '.join(KATEGORIE_BY_KEY)}"
        )
    return [KATEGORIE_BY_KEY[k] for k in keys]
