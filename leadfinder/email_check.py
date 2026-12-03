"""E-Mail-Adressen für den Versand prüfen: Syntax, Mailserver (MX) und Herkunft.

Der MX-Check läuft per DNS-over-HTTPS (Google/Cloudflare), funktioniert also
auch hinter einem HTTPS-Proxy. Adressen, deren Domain keinen Mailserver hat,
würden beim Versand zurückkommen und werden aussortiert.
"""
from __future__ import annotations

import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

FREEMAIL = ("gmail.", "googlemail.", "gmx.", "web.de", "t-online.", "yahoo.", "hotmail.",
            "outlook.", "live.", "arcor.", "netcologne.", "icloud.", "freenet.", "aol.",
            "online.de", "me.com", "mail.de", "posteo.", "vodafone", "unitybox", "kabelmail",
            "email.de", "gmx.net", "mail.ru", "msn.")
SYNTAX = re.compile(r"^[a-z0-9._%+\-]+@[a-z0-9\-]+(\.[a-z0-9\-]+)*\.[a-z]{2,}$")
DOH = [
    ("https://dns.google/resolve", {}),
    ("https://cloudflare-dns.com/dns-query", {"accept": "application/dns-json"}),
]

TYP_FIRMA = "Firmen-Domain"
TYP_FREEMAIL = "Freemail (GMX, T-Online …)"
TYP_FREMD = "Andere Domain – prüfen"


def domain(email: str) -> str:
    return email.partition("@")[2].lower().strip()


def ist_freemail(email: str) -> bool:
    d = domain(email)
    return any(f in d for f in FREEMAIL)


def typ(email: str, website: str) -> str:
    if ist_freemail(email):
        return TYP_FREEMAIL
    d = domain(email)
    web = re.sub(r"^https?://(www\.)?", "", (website or "").lower()).split("/")[0]
    if not web or web == d or web.endswith("." + d) or d.endswith("." + web):
        return TYP_FIRMA
    # gleicher Name, andere Endung (firma.de / firma.com)
    if web.split(".")[0] == d.split(".")[0]:
        return TYP_FIRMA
    return TYP_FREMD


def syntax_ok(email: str) -> bool:
    return bool(SYNTAX.match(email.lower())) and ".." not in email


def _mx(dom: str) -> bool | None:
    """True = Mailserver vorhanden, False = Domain kann keine Mails empfangen,
    None = nicht prüfbar (DNS-Dienst nicht erreichbar)."""
    for url, headers in DOH:
        try:
            r = requests.get(url, params={"name": dom, "type": "MX"}, headers=headers, timeout=10)
            data = r.json()
        except (requests.RequestException, ValueError):
            continue
        status = data.get("Status")
        if status == 3:          # NXDOMAIN – Domain existiert nicht
            return False
        if status != 0:
            continue
        mx = [a for a in data.get("Answer", []) if a.get("type") == 15]
        if mx:
            # "0 ." = Null-MX: Domain nimmt ausdrücklich keine Mails an
            return not all(a.get("data", "").strip().endswith(" .") for a in mx)
        # kein MX -> laut RFC wird auf den A-Record zugestellt
        try:
            r = requests.get(url, params={"name": dom, "type": "A"}, headers=headers, timeout=10)
            return bool([a for a in r.json().get("Answer", []) if a.get("type") == 1])
        except (requests.RequestException, ValueError):
            return None
    return None


def pruefe_domains(domains: set[str], cache_pfad: Path | None = None,
                   threads: int = 16, log=print) -> dict[str, bool | None]:
    cache: dict[str, bool | None] = {}
    if cache_pfad and cache_pfad.exists():
        try:
            cache = json.loads(cache_pfad.read_text(encoding="utf-8"))
        except ValueError:
            cache = {}
    offen = sorted(d for d in domains if d not in cache or cache[d] is None)
    log(f"Mailserver-Check für {len(offen)} Domains ({len(domains) - len(offen)} aus Cache) …")
    with ThreadPoolExecutor(max_workers=threads) as ex:
        for d, ok in zip(offen, ex.map(_mx, offen)):
            cache[d] = ok
    if cache_pfad:
        cache_pfad.write_text(json.dumps(cache), encoding="utf-8")
    return cache
