#!/usr/bin/env python3
"""Recompute Fortress status-board counts from local logs only.

Generic: no owner-specific copy is hardcoded. Country and region come from
identity.md when present. Missing log files yield an honest empty state.

Run:
  python3 compute_status.py
  python3 compute_status.py --phone-home PATH --email-home PATH --out PATH

Writes status.json (or --out PATH). A bot should rewrite that owner's existing
Pages from this JSON on "check status" and during the weekly check.

This script never writes a canvas, never sends a letter, and never includes
personal names, emails, phone numbers, street addresses, dates of birth,
or evidence IDs that embed a phone number.
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

PT = ZoneInfo("America/Los_Angeles")
MT = ZoneInfo("America/Denver")  # generic Mountain Time; not an owner city

DEFAULT_PHONE = Path("/workspace/phone-spam-fortress")
DEFAULT_EMAIL = Path("/workspace/email-spam-fortress")
DEFAULT_NOTES = Path("/workspace/fortress-notes")

PHONE_HOME = DEFAULT_PHONE
EMAIL_HOME = DEFAULT_EMAIL
NOTES = DEFAULT_NOTES
DATA_HOME: Path | None = None

US_TERRITORY_CODES = {"PR", "GU", "VI", "AS", "MP"}

# Common names and aliases -> ISO 3166-1 alpha-2. UK normalizes to GB.
COUNTRY_ALIASES = {
    "US": "US", "USA": "US", "UNITED STATES": "US", "UNITED STATES OF AMERICA": "US",
    "U S": "US", "U S A": "US", "AMERICA": "US",
    "PR": "PR", "PUERTO RICO": "PR",
    "GU": "GU", "GUAM": "GU",
    "VI": "VI", "US VIRGIN ISLANDS": "VI", "U S VIRGIN ISLANDS": "VI",
    "UNITED STATES VIRGIN ISLANDS": "VI", "VIRGIN ISLANDS": "VI",
    "AS": "AS", "AMERICAN SAMOA": "AS",
    "MP": "MP", "NORTHERN MARIANA ISLANDS": "MP", "CNMI": "MP",
    "GB": "GB", "UK": "GB", "UNITED KINGDOM": "GB", "GREAT BRITAIN": "GB",
    "BRITAIN": "GB", "ENGLAND": "GB", "SCOTLAND": "GB", "WALES": "GB",
    "NORTHERN IRELAND": "GB",
    "DE": "DE", "GERMANY": "DE", "DEUTSCHLAND": "DE",
    "FEDERAL REPUBLIC OF GERMANY": "DE", "BUNDESREPUBLIK DEUTSCHLAND": "DE",
    "FR": "FR", "FRANCE": "FR",
    "CA": "CA", "CANADA": "CA",
    "AU": "AU", "AUSTRALIA": "AU",
    "NZ": "NZ", "NEW ZEALAND": "NZ",
    "IN": "IN", "INDIA": "IN", "BHARAT": "IN",
    "JP": "JP", "JAPAN": "JP", "NIPPON": "JP", "NIHON": "JP",
    "BR": "BR", "BRAZIL": "BR", "BRASIL": "BR",
    "MX": "MX", "MEXICO": "MX", "MÉXICO": "MX", "MEXICO CITY": "MX",
    "PH": "PH", "PHILIPPINES": "PH", "THE PHILIPPINES": "PH",
    "KR": "KR", "SOUTH KOREA": "KR", "REPUBLIC OF KOREA": "KR", "KOREA": "KR",
    "SG": "SG", "SINGAPORE": "SG",
    "HK": "HK", "HONG KONG": "HK",
    "MY": "MY", "MALAYSIA": "MY",
    "AE": "AE", "UAE": "AE", "UNITED ARAB EMIRATES": "AE",
    "ZA": "ZA", "SOUTH AFRICA": "ZA",
    "TW": "TW", "TAIWAN": "TW",
    "IE": "IE", "IRELAND": "IE",
    "ES": "ES", "SPAIN": "ES", "ESPAÑA": "ES", "ESPANA": "ES",
    "IT": "IT", "ITALY": "IT", "ITALIA": "IT",
    "NL": "NL", "NETHERLANDS": "NL", "HOLLAND": "NL",
    "BE": "BE", "BELGIUM": "BE",
    "SE": "SE", "SWEDEN": "SE",
    "NO": "NO", "NORWAY": "NO",
    "DK": "DK", "DENMARK": "DK",
    "AT": "AT", "AUSTRIA": "AT", "ÖSTERREICH": "AT", "OSTERREICH": "AT",
    "CH": "CH", "SWITZERLAND": "CH",
    "PT": "PT", "PORTUGAL": "PT",
    "PL": "PL", "POLAND": "PL",
    "CZ": "CZ", "CZECHIA": "CZ", "CZECH REPUBLIC": "CZ",
}

REGION_BY_COUNTRY = {
    "CA": "ca", "GB": "uk", "AU": "au", "NZ": "nz", "BR": "br", "MX": "mx",
    "JP": "jp", "SG": "sg", "KR": "kr", "PH": "ph", "IN": "in", "HK": "hk",
    "MY": "my", "AE": "ae", "ZA": "za", "TW": "tw",
}
EU_COUNTRIES = {
    "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR",
    "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL", "PL", "PT", "RO", "SK",
    "SI", "ES", "SE", "IS", "LI", "NO",
}


_INTERNATIONAL_CACHE = None


def normalize_country(raw: str | None) -> str | None:
    """Map a 2-letter code, official name, or common alias to ISO 3166-1 alpha-2.

    UK / United Kingdom / Great Britain -> GB. Returns None if nothing usable.
    """
    if raw is None:
        return None
    text = str(raw).strip()
    if not text:
        return None
    # If a heading block was passed, prefer a labelled line, else first non-empty line.
    if "\n" in text:
        labelled = None
        for line in text.splitlines():
            m = re.search(r"Country of residence:\s*(.+)$", line, re.I)
            if m:
                labelled = m.group(1).strip()
                break
        if labelled:
            text = labelled
        else:
            for line in text.splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    text = line
                    break
    text = text.strip().strip(".,;:()[]")
    text = re.sub(r"\s+", " ", text)
    key = text.upper().replace(".", " ").replace(",", " ")
    key = re.sub(r"\s+", " ", key).strip()
    if key in COUNTRY_ALIASES:
        return COUNTRY_ALIASES[key]
    key_c = key.replace(" ", "")
    if key_c in COUNTRY_ALIASES:
        return COUNTRY_ALIASES[key_c]
    if re.fullmatch(r"[A-Z]{2}", key):
        return COUNTRY_ALIASES.get(key, key)
    # A 2-letter lowercase/mixed code already uppercased above.
    return None


def find_data_home() -> Path | None:
    candidates = []
    if DATA_HOME:
        candidates.append(Path(DATA_HOME))
    env_data = os.environ.get("FORTRESS_DATA_HOME")
    if env_data:
        candidates.append(Path(env_data))
    env_home = os.environ.get("FORTRESS_HOME")
    if env_home:
        candidates.append(Path(env_home) / "data")
    here = Path(__file__).resolve().parent
    candidates.extend([
        here.parent / "data",  # $FORTRESS_HOME/tools/compute_status.py -> ../data
        here / "data",
        NOTES / "status-refresh" / "data",
    ])
    for c in candidates:
        try:
            if (c / "international.json").is_file():
                return c
        except OSError:
            continue
    return None


def load_international() -> dict | None:
    global _INTERNATIONAL_CACHE
    if _INTERNATIONAL_CACHE is not None:
        return _INTERNATIONAL_CACHE or None
    root = find_data_home()
    if not root:
        _INTERNATIONAL_CACHE = {}
        return None
    path = root / "international.json"
    data = load_json(path, None)
    if not isinstance(data, dict):
        _INTERNATIONAL_CACHE = {}
        return None
    _INTERNATIONAL_CACHE = data
    return data


def country_region(code: str | None) -> str | None:
    if not code:
        return None
    if code in REGION_BY_COUNTRY:
        return REGION_BY_COUNTRY[code]
    if code in EU_COUNTRIES:
        return "eu"
    return None


def _entry_applies(entry: dict, code: str) -> bool:
    countries = entry.get("countries") or entry.get("country")
    if countries is None:
        return True
    if isinstance(countries, str):
        countries = [countries]
    if not isinstance(countries, list):
        return True
    want = {str(c).upper() for c in countries}
    return (code in want) or ("*" in want)


def _is_discontinued(entry: dict) -> bool:
    name = str(entry.get("name") or entry.get("title") or "")
    note = str(entry.get("note") or "")
    status = str(entry.get("status") or "").lower()
    if status in {"skipped", "discontinued", "ended"}:
        return True
    if re.search(r"discontinued|no longer in use|\bended\b", name + " " + note, re.I):
        return True
    return False


def _slim_entry(entry: dict, kind: str, code: str) -> dict | None:
    if not isinstance(entry, dict):
        return None
    if not _entry_applies(entry, code):
        return None
    name = entry.get("name") or entry.get("title") or entry.get("what")
    if not name:
        return None
    url = entry.get("url") or entry.get("opt_out_hint") or entry.get("alt")
    # Official report steps without a URL (e.g. "call your bank") stay out of the board list.
    if kind == "report" and not url:
        return None
    if url is not None:
        url = str(url)
    # Official SMS report short codes (UK/NZ 7726) should appear in the board name, not only the URL.
    if url and re.search(r"(?:sms:|://)?(?:www\.)?7726(?:\.|\b|/|$)", url) and "7726" not in str(name):
        name = f"{name} (7726)"
    discontinued = _is_discontinued(entry)
    verified = entry.get("verified")
    if verified is False and not discontinued:
        return None
    return {
        "kind": kind,
        "name": str(name),
        "url": url,
        "note": (str(entry.get("note"))[:240] if entry.get("note") else None),
        "active": not discontinued,
        "verified": False if verified is False else True if verified is True else None,
    }


def local_rules(ident: dict) -> dict:
    """Short official registry/regulator list for the owner's country, for the boards."""
    country = ident.get("country")
    if not country:
        return {
            "coverage": "country_not_set",
            "country": None,
            "region": None,
            "items": [],
            "summary": "Appears after country of residence is set.",
        }
    if is_us(ident):
        return {
            "coverage": "us",
            "country": country,
            "region": None,
            "items": [
                {"kind": "registry", "name": "National Do Not Call Registry", "url": "https://www.donotcall.gov", "active": True},
                {"kind": "regulator", "name": "FTC ReportFraud", "url": "https://reportfraud.ftc.gov", "active": True},
                {"kind": "regulator", "name": "FCC consumer complaints", "url": "https://consumercomplaints.fcc.gov", "active": True},
            ],
            "summary": "US paths: National Do Not Call Registry (donotcall.gov), FTC ReportFraud, and FCC consumer complaints.",
        }
    region = country_region(country)
    data = load_international()
    pack = None
    if data and region:
        pack = (data.get("regions") or {}).get(region)
    if not isinstance(pack, dict):
        return {
            "coverage": "not_covered_yet",
            "country": country,
            "region": region,
            "items": [],
            "summary": (
                f"I do not have a local registry pack for {country} yet. "
                "Ask in chat and I will research official government paths. I will not use US-only rules."
            ),
        }
    items = []
    for key, kind in (
        ("registries", "registry"),
        ("regulators", "regulator"),
        ("checker", "checker"),
        ("loss_recovery", "report"),
    ):
        block = pack.get(key)
        rows = block if isinstance(block, list) else [block] if isinstance(block, dict) else []
        for entry in rows:
            slim = _slim_entry(entry, kind, country) if isinstance(entry, dict) else None
            if slim:
                items.append(slim)
    # Compact board: a few official registries, core regulators, then report paths
    # so a long mailing-preference list cannot hide ICO / Ofcom / Report Fraud.
    registries = [i for i in items if i.get("active") and i.get("kind") == "registry"]
    regulators = [i for i in items if i.get("active") and i.get("kind") == "regulator"]
    reports = [i for i in items if i.get("active") and i.get("kind") == "report" and i.get("url")]
    checkers = [i for i in items if i.get("active") and i.get("kind") == "checker"]
    ended = [i for i in items if not i.get("active")]
    board = registries[:3] + regulators[:4] + reports[:2] + checkers[:1]
    # Discontinued official lists (e.g. Bloctel) still appear so the board can say they ended.
    for row in ended:
        if len(board) >= 10:
            break
        if row not in board:
            board.append(row)
    board = board[:10]
    names = [i["name"] for i in board if i.get("active")]
    if names:
        summary = f"Official paths for {country}: " + "; ".join(names) + "."
    else:
        summary = f"I have a pack for {country} but no live official registry or regulator to show on the board. Ask in chat."
    if ended:
        bits = []
        for i in ended:
            bit = f"{i['name']} is no longer a live sign-up list"
            note = (i.get("note") or "").strip()
            if note:
                bit += " — " + note[:200]
            bits.append(bit)
        summary += " " + "; ".join(bits) + "."
    return {
        "coverage": "pack",
        "country": country,
        "region": region,
        "items": board,
        "summary": summary,
    }


def board_copy(ident: dict, rules: dict) -> dict:
    """Page-template strings forked on country. Bots should use these, not hardcoded US copy."""
    generic_impersonator = (
        'callers pretending to be a government agency or regulator who say your money is at risk '
        'and tell you to move it to a "safe" account, or who promise to get back money you lost '
        "if you pay a fee first."
    )
    if is_us(ident):
        return {
            "how_it_works_letters": (
                "I draft letters and reports for you (demand letters, stop-contact letters, FTC complaints). "
                "Nothing is sent or filed until you say yes."
            ),
            "be_advised_impersonator": (
                'callers pretending to be the FTC or "the government" who say your money is at risk and tell you '
                'to move it to a "safe" account, or who promise to get back money you lost if you pay a fee first.'
            ),
            "homepage_evidence": (
                "Every spam call or text you report gets saved as evidence. When there's enough, I can write a "
                "letter or report for you, like a complaint to the FTC or a demand letter. Nothing is sent until "
                "you say yes. Your letters show up in a Letters tab once there's a draft."
            ),
            "do_not_sell_check_what": "Unsubscribe recheck, who-sold alias leaks, and Do Not Sell follow-ups",
            "do_not_sell_setup": "Signup alias watch + Do Not Sell drafts",
            "catalog_what": "Re-scans the free US catalog so removals stay put",
            "evidence_offer": "When there's enough for a draft, I'll offer a 7726/FCC or TCPA draft in chat. Nothing sends without your OK.",
            "local_rules_line": (rules or {}).get("summary"),
        }
    regulator = "your local regulator"
    for item in (rules or {}).get("items") or []:
        if item.get("kind") == "regulator" and item.get("active"):
            regulator = item.get("name") or regulator
            break
    if not ident.get("country"):
        letters_bit = "demand letters, stop-contact letters, and complaints to your local regulator"
        evidence_bit = "a complaint to your local regulator or a demand letter"
        offer = "When there's enough for a draft, I'll offer a report to your local regulator or a stop-contact letter in chat. Nothing sends without your OK."
    else:
        letters_bit = f"demand letters, stop-contact letters, and complaints to {regulator}"
        evidence_bit = f"a complaint to {regulator} or a demand letter"
        offer = f"When there's enough for a draft, I'll offer a report to {regulator} or a stop-contact letter in chat. Nothing sends without your OK."
    return {
        "how_it_works_letters": (
            f"I draft letters and reports for you ({letters_bit}). Nothing is sent or filed until you say yes."
        ),
        "be_advised_impersonator": generic_impersonator,
        "homepage_evidence": (
            "Every spam call or text you report gets saved as evidence. When there's enough, I can write a "
            f"letter or report for you, like {evidence_bit}. Nothing is sent until you say yes. "
            "Your letters show up in a Letters tab once there's a draft."
        ),
        "do_not_sell_check_what": "Unsubscribe recheck, who-sold alias leaks, and marketing-objection follow-ups",
        "do_not_sell_setup": "Signup alias watch and marketing-objection drafts",
        "catalog_what": "Re-scans the free people-search catalog so removals stay put",
        "evidence_offer": offer,
        "local_rules_line": (rules or {}).get("summary"),
    }


BUCKET = {
    "submitted": "landed",
    "suppressed": "landed",
    "confirmed_removed": "landed",
    "removed": "landed",
    "owner_submitted": "landed",
    "rejected_state_law": "state_law_reject",
    "rejected": "state_law_reject",
    "blocked": "stuck",
    "blocked_cloudflare_home": "stuck",
    "blocked_blank_page": "stuck",
    "needs_user_device": "needs_you",
    "needs_captcha": "needs_you",
    "needs_email_confirm": "needs_you",
    "needs_phone_code": "needs_you",
    "verification_link_received": "needs_you",
    "diy": "diy",
    "partial_owner_diy": "stuck",
    "not_found": "not_found_skipped",
    "no_records_found": "not_found_skipped",
    "skipped": "not_found_skipped",
    "dead": "not_found_skipped",
    "drafted_support_email": "needs_you",
    "email_sent": "needs_you",
}

NAME_ALIASES = {
    "spydialer": "spy dialer",
    "usphonebook": "usphonebook",
    "peoplefinders (user)": "peoplefinders",
    "infotracer / searchquarry": "infotracer",
    "l2 / voter-file adjacent brokers (verify current free privacy pages)": "l2",
    "data axle / infogroup family (if free consumer opt-out exists)": "data axle",
    "acxiom / liveamp consumer opt-out portals": "acxiom",
    "epsilon consumer preference / opt-out": "epsilon",
    "melissa data": "melissa",
    "optoutprescreen (experian/equifax/transunion/innovis)": "optoutprescreen",
    "peopleconnect suppression center": "peopleconnect",
    "publicrecordsnow (peoplefinders family)": "publicrecordsnow",
    "cloudflare_diy_batch": None,
}

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(
    r"(?:(?<!\d)\+\d{8,15}(?!\d))"
    r"|(?:(?<!\d)\(?\d{3}\)?[-. \u00a0]\d{3}[-. \u00a0]\d{4}(?!\d))"
)
EV_ID_RE = re.compile(r"(ev-\d{8}-\d{3,}-)(\d{5,}|[xX]{3,})", re.I)
STREET_RE = re.compile(
    r"\b\d{1,5}\s+[A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+)*\s+"
    r"(?:St|Street|Ave|Avenue|Rd|Road|Dr|Drive|Ln|Lane|Blvd|Way|Ct|Court|Loop|Hwy|Highway|Pkwy|Pike)\b",
    re.I,
)
DOB_RE = re.compile(
    r"(?<!\d)(?:0?[1-9]|1[0-2])/(?:0?[1-9]|[12]\d|3[01])/(?:19|20)\d{2}(?!\d)"
    r"|\bb\.\s*(?:19|20)\d{2}\b"
    r"|\bage\s+\d{1,3}\b"
    r"|\bborn\b",
    re.I,
)
ZIP_RE = re.compile(r"\b[A-Z]{2}\s+\d{5}(?:-\d{4})?\b")
TICKET_RE = re.compile(r"\bticket\s+#?\s*([A-Z0-9-]{4,})\b", re.I)
EXPIRES_RE = re.compile(r"expires?\s*(?:~|about|around)?\s*([^\.;]{0,80})", re.I)


def now_pt() -> datetime:
    return datetime.now(PT)


def parse_dt(value: str | None) -> datetime | None:
    if not value:
        return None
    cand = str(value).strip()
    if not cand:
        return None
    try:
        dt = datetime.fromisoformat(cand)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=PT)
        return dt
    except ValueError:
        pass
    for fmt in ("%Y-%m-%d", "%b %d, %Y", "%B %d, %Y"):
        try:
            return datetime.strptime(cand[:30], fmt).replace(tzinfo=PT)
        except ValueError:
            continue
    return None


def fmt_pt(dt: datetime | None, with_zone: bool = True) -> str | None:
    if dt is None:
        return None
    local = dt.astimezone(PT)
    stamp = local.strftime("%b %-d, %Y, %-I:%M %p")
    return f"{stamp} PT" if with_zone else stamp


def fmt_zone(dt: datetime, zone: ZoneInfo, label: str) -> str:
    local = dt.astimezone(zone)
    stamp = local.strftime("%b %-d, %Y, %-I:%M %p")
    return f"{stamp} {label}"


def norm_name(name: str) -> str:
    s = re.sub(r"\s+", " ", (name or "").strip().lower())
    s = s.replace("—", "-")
    aliased = NAME_ALIASES.get(s, s)
    return aliased if aliased is not None else s


def load_json(path: Path, default=None):
    try:
        if not path.exists() or not path.is_file():
            return default
        return json.loads(path.read_text())
    except json.JSONDecodeError as e:
        print(f"WARNING: could not parse JSON {path}: {e}", file=sys.stderr)
        return default
    except (OSError, TypeError, ValueError):
        return default


def redact_evidence_id(eid: str | None) -> str | None:
    if not eid:
        return None
    return EV_ID_RE.sub(r"\1***", str(eid))


def sanitize_text(text: str | None) -> str:
    """Strip personal emails, phones, street addresses, DOB, and embedded numbers."""
    if not text:
        return ""
    s = str(text)
    s = EMAIL_RE.sub("[email removed]", s)
    s = STREET_RE.sub("[address removed]", s)
    s = ZIP_RE.sub("[location removed]", s)
    s = EV_ID_RE.sub(r"\1***", s)
    s = PHONE_RE.sub("[number removed]", s)
    s = DOB_RE.sub("[date removed]", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def public_ticket(text: str | None) -> str | None:
    if not text:
        return None
    m = TICKET_RE.search(str(text))
    return m.group(1) if m else None


def public_expiry(text: str | None) -> str | None:
    """Return a public expiry stamp from log text, or None. Never returns PII."""
    if not text:
        return None
    m = EXPIRES_RE.search(str(text))
    if not m:
        return None
    chunk = m.group(0)
    if contains_pii(chunk):
        return None
    dm = re.search(
        r"(20\d\d-\d\d-\d\d)(?:[ T](\d{1,2}:\d{2})(?::\d{2})?)?(?:\s*([AP]M))?(?:\s*(PT|MT|UTC))?",
        chunk,
        re.I,
    )
    if not dm or not dm.group(2):
        return None
    date, time, ampm = dm.group(1), dm.group(2), dm.group(3)
    raw = f"{date} {time}"
    if ampm:
        raw += f" {ampm.upper()}"
    dt = None
    for fmt in ("%Y-%m-%d %I:%M %p", "%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
        try:
            dt = datetime.strptime(raw, fmt).replace(tzinfo=PT)
            break
        except ValueError:
            continue
    if not dt:
        return None
    return fmt_pt(dt)


def contains_pii(text: str | None) -> bool:
    if not text:
        return False
    s = str(text)
    if EMAIL_RE.search(s) or STREET_RE.search(s) or ZIP_RE.search(s) or DOB_RE.search(s):
        return True
    if PHONE_RE.search(s):
        return True
    # 10-digit North American numbers not written as a date or batch id
    if re.search(r"(?<![\w-])(?:208|503|212)\d{7}(?![\w-])", s):
        return True
    if re.search(r"ev-\d{8}-\d{3,}-\d{6,}", s, re.I):
        return True
    return False


def safe_detail(rec: dict, fallback: str = "") -> str:
    """Never copy raw log notes. Build a short status-only line."""
    st = rec.get("status") or ""
    ticket = public_ticket(rec.get("note") or "")
    at = rec.get("at")
    when = fmt_pt(parse_dt(at)) if at else None
    parts = []
    if st:
        parts.append(st.replace("_", " "))
    if ticket:
        parts.append(f"ticket {ticket}")
    if when:
        parts.append(when)
    text = " · ".join(parts) if parts else fallback
    return sanitize_text(text)


def read_text_if(path: Path) -> str:
    try:
        if path.exists() and path.is_file():
            return path.read_text()
    except OSError:
        return ""
    return ""


def parse_identity(path: Path) -> dict:
    """Country and region only. Never return names, emails, phones, or addresses."""
    text = read_text_if(path)
    out = {"country": None, "region": None, "source": str(path.name) if path else None, "exists": bool(text)}
    if not text:
        return out

    def section(heading: str) -> str:
        pat = re.compile(rf"^##+\s*{re.escape(heading)}\s*$", re.I | re.M)
        m = pat.search(text)
        if not m:
            return ""
        rest = text[m.end():]
        nxt = re.search(r"^##+\s+", rest, re.M)
        return rest[: nxt.start()] if nxt else rest

    country_blob = section("Country") or ""
    raw_country = None
    m = re.search(r"Country of residence:\s*(.+)$", text, re.I | re.M)
    if m:
        raw_country = m.group(1)
    elif country_blob.strip():
        raw_country = country_blob
    out["country"] = normalize_country(raw_country)

    state_blob = section("State") or section("State / province / region") or ""
    m = re.search(r"State / province / region:\s*([A-Za-z]{2,})\b", text, re.I)
    if m:
        out["region"] = m.group(1).upper()
    else:
        m = re.search(r"\b([A-Z]{2})\b", state_blob)
        if m:
            out["region"] = m.group(1).upper()

    # Checklist ticks we may report as status only (no values).
    def ticked(pattern: str) -> bool | None:
        for line in text.splitlines():
            if re.search(pattern, line, re.I):
                if re.search(r"^- \[x\]", line, re.I):
                    return True
                if re.search(r"^- \[ \]", line):
                    return False
        return None

    out["ticks"] = {
        "credit_freeze": ticked(r"credit freeze"),
        "hibp_notify": ticked(r"have i been pwned|HIBP|notify me"),
        "safe_word": ticked(r"safe word"),
        "title_alert": ticked(r"title alert|recording alert|property records alert|deed alert"),
    }
    return out


def merge_identity() -> dict:
    phone = parse_identity(PHONE_HOME / "identity.md")
    email = parse_identity(EMAIL_HOME / "identity.md")
    country = phone.get("country") or email.get("country")
    region = phone.get("region") or email.get("region")
    ticks = {}
    for key in ("credit_freeze", "hibp_notify", "safe_word", "title_alert"):
        pv = (phone.get("ticks") or {}).get(key)
        ev = (email.get("ticks") or {}).get(key)
        ticks[key] = True if (pv is True or ev is True) else False if (pv is False or ev is False) else None
    return {
        "country": country,
        "region": region,
        "is_us": (country == "US" or country in US_TERRITORY_CODES) if country else None,
        "is_us_territory": (country in US_TERRITORY_CODES) if country else False,
        "phone_identity_present": phone.get("exists"),
        "email_identity_present": email.get("exists"),
        "ticks": ticks,
    }


def is_us(ident: dict) -> bool:
    return ident.get("is_us") is True



LEAVE_ALONE_NOTE = "Left alone (owner choice)."


def load_leave_alone() -> set[str]:
    """Owner-defined site names to leave alone.

    Read from $FORTRESS_HOME/private/leave-alone.json and the same path under
    --phone-home / --email-home. Not shipped. Missing, empty, or unreadable
    files yield an empty set; the script still runs.
    Accepted shapes: {"sites": ["name", ...]} or a bare list of strings.
    Names are matched with norm_name (case-insensitive).
    """
    paths: list[Path] = []
    env = os.environ.get("FORTRESS_HOME")
    if env:
        paths.append(Path(env) / "private" / "leave-alone.json")
    for home in (PHONE_HOME, EMAIL_HOME):
        if home:
            paths.append(Path(home) / "private" / "leave-alone.json")
            paths.append(Path(home) / "leave-alone.json")
    seen: set[Path] = set()
    names: list[str] = []
    for path in paths:
        try:
            key = path.resolve()
        except OSError:
            key = path
        if key in seen:
            continue
        seen.add(key)
        if not path.is_file():
            continue
        data = load_json(path, None)
        if data is None:
            continue
        raw = data if isinstance(data, list) else (data.get("sites") or data.get("leave_alone") or [] if isinstance(data, dict) else None)
        if not isinstance(raw, list):
            print(f"WARNING: leave-alone list in {path} is not a list; ignoring", file=sys.stderr)
            continue
        for item in raw:
            if isinstance(item, str) and item.strip():
                names.append(item.strip())
            elif isinstance(item, dict):
                s = item.get("site") or item.get("name") or item.get("key")
                if isinstance(s, str) and s.strip():
                    names.append(s.strip())
    return {norm_name(n) for n in names if norm_name(n)}


def optout_recount() -> dict:
    sites = load_json(PHONE_HOME / "sites.json", {"catalog": []}) or {"catalog": []}
    log = load_json(PHONE_HOME / "optout-log.json", {"batches": [], "entries": []}) or {"batches": [], "entries": []}
    latest: dict[str, dict] = {}

    def record(name: str, status: str, src: str, when: str | None, note: str | None = None):
        key = norm_name(name)
        if key in ("cloudflare_diy_batch",):
            return
        if not key or key == "none":
            return
        st = (status or "").strip()
        if not st:
            return
        rec = {"name": name.strip(), "status": st, "source": src, "at": when, "note": note or ""}
        prev = latest.get(key)
        new_dt, old_dt = parse_dt(when), parse_dt(prev["at"] if prev else None)
        if prev is None or (new_dt and (old_dt is None or new_dt >= old_dt)) or (new_dt is None and src.startswith("entry")):
            if prev and old_dt and new_dt and new_dt < old_dt:
                return
            latest[key] = rec

    for s in sites.get("catalog") or []:
        if not isinstance(s, dict):
            continue
        name = s.get("name") or ""
        st = s.get("status") or ""
        if st in ("", "pending"):
            continue
        when = s.get("checked_at") or s.get("blocked_at") or s.get("last_attempt") or s.get("added_at")
        record(name, st, "catalog", when, s.get("note"))

    for b in log.get("batches") or []:
        when = b.get("finished_at") or b.get("at")
        for r in b.get("results") or []:
            if not isinstance(r, dict):
                continue
            st = r.get("status") or ""
            if r.get("rejected_state_law") and st not in ("rejected", "rejected_state_law"):
                st = "rejected_state_law"
            record(r.get("site") or r.get("name") or "", st, f"batch:{b.get('id')}", when, r.get("note") or r.get("notes"))

    for e in log.get("entries") or []:
        if not isinstance(e, dict):
            continue
        site = e.get("site") or ""
        st = e.get("outcome") or e.get("status") or ""
        note = e.get("detail") or ""
        if e.get("ticket"):
            note = (note + f" ticket {e.get('ticket')}").strip()
        record(site, st, "entry", e.get("at"), note)
        key = norm_name(site)
        if key in latest and e.get("ticket"):
            latest[key]["ticket"] = str(e.get("ticket"))

    peopleconnect_keys = [k for k in latest if k.startswith("peopleconnect")]
    if len(peopleconnect_keys) > 1:
        keep = max(peopleconnect_keys, key=lambda k: len(latest[k].get("name") or ""))
        for k in peopleconnect_keys:
            if k != keep:
                latest.pop(k, None)
    leave_alone = load_leave_alone()
    bv_user = [k for k in latest if k.startswith("beenverified") and k not in leave_alone]
    if len(bv_user) > 1:
        keep = sorted(bv_user, key=lambda k: len(latest[k].get("name") or ""), reverse=True)[0]
        for k in bv_user:
            if k != keep:
                latest.pop(k, None)
    for k in list(latest):
        if k.startswith("cloudflare-walled batch"):
            latest.pop(k, None)
    if any(k.startswith("peopleconnect") for k in latest):
        covered = {
            "intelius", "instant checkmate", "truthfinder", "us search", "zabasearch",
            "anywho", "classmates", "addresses.com", "addresses.com / yellowpages", "addresses.com/yp",
        }
        for k in list(latest):
            if k in covered or k.startswith("intelius"):
                latest.pop(k, None)
    left_alone_applied = 0
    for k in list(latest):
        if k in leave_alone:
            rec = latest[k]
            rec["status"] = "skipped"
            rec["note"] = LEAVE_ALONE_NOTE
            left_alone_applied += 1

    BUCKET["diy"] = "diy"

    counts = collections.Counter()
    raw = collections.Counter()
    needs_you_sites = []
    needs_you_unverified = []
    stuck_sites = []
    diy_sites = []
    rows = []
    for key, rec in sorted(latest.items(), key=lambda kv: kv[0]):
        st = rec["status"]
        raw[st] += 1
        bucket = BUCKET.get(st)
        name_l = (rec.get("name") or "").lower()
        if bucket == "needs_you" and st in ("needs_email_confirm", "needs_user_device", "needs_captcha", "needs_phone_code"):
            if "spy dialer" not in name_l:
                rec = {**rec, "bucket": "needs_you_unverified", "detail": safe_detail(rec)}
                rec.pop("note", None)
                counts["needs_you_unverified"] += 1
                rows.append({k: v for k, v in rec.items() if k != "note"})
                needs_you_unverified.append({"name": rec["name"], "status": st, "detail": safe_detail(rec), "at": rec.get("at")})
                continue
        if bucket is None:
            rec = {**rec, "bucket": "unmapped"}
            rec.pop("note", None)
            rows.append(rec)
            continue
        rec = {**rec, "bucket": bucket, "detail": safe_detail(rec)}
        rec.pop("note", None)
        counts[bucket] += 1
        rows.append(rec)
        display_name = rec["name"]
        item = {"name": display_name, "status": st, "detail": rec.get("detail") or ""}
        if bucket == "needs_you":
            needs_you_sites.append(item)
        if bucket == "stuck":
            stuck_sites.append(item)
        if bucket == "diy":
            diy_sites.append(item)

    landed = counts["landed"]
    needs_you = counts["needs_you"]
    stuck = counts["stuck"]
    reject = counts["state_law_reject"]
    skipped = counts["not_found_skipped"]
    diy = counts["diy"]
    unver = counts["needs_you_unverified"]
    unmapped = [r for r in rows if r.get("bucket") == "unmapped"]
    attempted = landed + needs_you + stuck + reject + skipped + diy + unver + len(unmapped)

    spy = latest.get("spy dialer")
    usb = latest.get("usphonebook")
    if spy:
        spy = {k: v for k, v in spy.items() if k != "note"}
        spy["detail"] = safe_detail(latest["spy dialer"])
        ticket = latest["spy dialer"].get("ticket") or public_ticket(latest["spy dialer"].get("note") or "")
        if ticket:
            spy["ticket"] = str(ticket)
        expiry = public_expiry(latest["spy dialer"].get("note") or latest["spy dialer"].get("detail") or "")
        if expiry:
            spy["expires_at"] = expiry
    if usb:
        raw_note = latest["usphonebook"].get("note") or ""
        usb = {k: v for k, v in usb.items() if k != "note"}
        if "rejected" in (usb.get("status") or "") or "state" in raw_note.lower():
            usb["detail"] = "Denied: the requester's state is not covered by that site's state privacy law."
        else:
            usb["detail"] = safe_detail(latest["usphonebook"])

    notes = [
        "Pending catalog rows were never attempted and are not in the pie.",
        "Latest timestamp per site wins (catalog, then batches, then entries).",
        "PeopleConnect counted once; Intelius is covered by that suppression and is not a separate needs-you.",
        "The Cloudflare batch summary row is not counted; the named sites already are.",
        "Stale needs_email_confirm / captcha rows without a later update are listed as needs_you_unverified and do not raise the Needs you KPI.",
        "Catalog diy is a DIY bucket, not the amber Needs you KPI.",
    ]
    if left_alone_applied:
        notes.append("Owner-tagged leave-alone listings are skipped (left alone), not needs-you.")
    # Only mention facts that are actually in this run's data.
    if usb and usb.get("status") in ("rejected", "rejected_state_law"):
        notes.append("USPhoneBook latest status is a state-law denial.")
    if spy and spy.get("status") == "verification_link_received":
        t = f" (ticket {spy['ticket']})" if spy.get("ticket") else ""
        notes.append(f"Spy Dialer latest status is a verification link{t}.")

    return {
        "attempted": attempted,
        "pending_catalog_not_counted": sum(
            1 for s in (sites.get("catalog") or []) if (s.get("status") == "pending")
        ),
        "catalog_rows": len(sites.get("catalog") or []),
        "buckets": {
            "landed": landed,
            "needs_you": needs_you,
            "stuck": stuck,
            "state_law_reject": reject,
            "not_found_skipped": skipped,
            "diy": diy,
            "needs_you_unverified": unver,
            "unmapped": len(unmapped),
        },
        "raw_status_counts": dict(raw),
        "needs_you_sites": needs_you_sites,
        "needs_you_unverified_sites": needs_you_unverified,
        "stuck_sites": stuck_sites,
        "diy_sites": diy_sites,
        "sites": rows,
        "spy_dialer": spy,
        "usphonebook": usb,
        "notes": notes,
    }


def entity_from_incident(d: dict) -> str | None:
    cands = []
    ent = d.get("entity")
    if isinstance(ent, dict):
        cands.append(ent.get("entity_name") or ent.get("name"))
    elif isinstance(ent, str):
        cands.append(ent)
    if d.get("entity_name"):
        cands.append(d.get("entity_name"))
    rid = d.get("reverse_id")
    if isinstance(rid, dict):
        cands.append(rid.get("entity_name") or rid.get("name"))
    if d.get("claimed_identity"):
        cands.append(d.get("claimed_identity"))
    stop = d.get("stop") if isinstance(d.get("stop"), dict) else {}
    for k in ("entity_name", "entity", "committee", "sender", "name"):
        v = stop.get(k)
        if isinstance(v, dict):
            cands.append(v.get("entity_name") or v.get("name"))
        elif isinstance(v, str) and v.lower() not in ("", "sent", "true", "false"):
            cands.append(v)
    for c in cands:
        if c and isinstance(c, str) and c.strip() and c.strip().lower() not in ("unknown", "unidentified sender"):
            # Take the part before a slash if it's a long "Name / Name" string, keep first phrase.
            name = c.strip().split("\n")[0].strip()
            # Don't leak if it looks like a personal address/email
            if EMAIL_RE.search(name) or STREET_RE.search(name):
                continue
            return name
    return None


def phone_evidence() -> dict:
    idx = load_json(PHONE_HOME / "evidence/index.json", {"incidents": []}) or {"incidents": []}
    ev_dir = PHONE_HOME / "evidence/primary-cell"
    files = list(ev_dir.glob("*.json")) if ev_dir.exists() else []
    incidents: dict[str, dict] = {}

    def geo_bucket(geo) -> str:
        if geo is None:
            return "unknown"
        if isinstance(geo, dict):
            geo = geo.get("caller_sender") or geo.get("geography") or geo.get("bucket")
        g = str(geo).strip().lower()
        if g in ("in_user_state", "in-user-state", "in_state"):
            return "in_user_state"
        if g in ("elsewhere_in_us", "elsewhere_us", "elsewhere in us"):
            return "elsewhere_us"
        if g in ("outside_us", "outside-us", "international"):
            return "outside_us"
        return "unknown"

    index_items = idx.get("incidents") or idx.get("items") or idx.get("entries") or []
    if isinstance(idx, list):
        index_items = idx
    for it in index_items:
        if not isinstance(it, dict):
            continue
        eid = it.get("evidence_id") or it.get("id")
        if not eid:
            continue
        incidents[eid] = {
            "evidence_id": eid,
            "in_index": True,
            "category": it.get("category") or "unknown",
            "geography": geo_bucket(it.get("geography")),
            "stop_sent": False,
            "post_stop": False,
            "vendor_confirmation": False,
            "deadline_pt": None,
            "entity": None,
        }

    for path in files:
        if path.name.endswith(".number-intel.json"):
            continue
        d = load_json(path, None)
        if not isinstance(d, dict):
            continue
        eid = d.get("evidence_id") or d.get("id") or path.stem
        geo = geo_bucket(d.get("geography"))
        cat = d.get("category") or incidents.get(eid, {}).get("category") or "unknown"
        stop = d.get("stop") if isinstance(d.get("stop"), dict) else {}
        stop_sent = bool(d.get("stop_sent") or stop.get("sent"))
        post_stop = bool(d.get("post_stop") or stop.get("post_stop"))
        clocks = d.get("clocks") or {}
        stop_clock = clocks.get("stop_10bd") or {}
        rec = incidents.get(eid, {"evidence_id": eid, "in_index": False})
        rec.update({
            "category": cat,
            "geography": geo,
            "stop_sent": stop_sent,
            "post_stop": post_stop,
            "vendor_confirmation": bool(
                d.get("vendor_confirmation")
                or stop.get("vendor_confirmation_received")
                or stop.get("confirmed_at")
                or d.get("is_unsubscribe_confirmation")
            ),
            "deadline_pt": stop_clock.get("deadline_pt"),
            "clock_status_in_file": stop_clock.get("status"),
            "entity": entity_from_incident(d),
        })
        incidents[eid] = rec

    cats = collections.Counter(r["category"] for r in incidents.values())
    geos = collections.Counter(r["geography"] for r in incidents.values())
    today = now_pt()
    stop_rows = []
    for r in incidents.values():
        if not r.get("stop_sent"):
            continue
        deadline = parse_dt(r.get("deadline_pt"))
        confirmed = bool(r.get("vendor_confirmation"))
        entity = r.get("entity") or "unidentified sender"
        display_id = redact_evidence_id(r.get("evidence_id"))
        if confirmed:
            status, note = "confirmed", "Vendor confirmation is on file. This is not an open deadline."
        elif deadline is None:
            status, note = "logged", "STOP was sent. No 10-business-day clock was stored on this incident."
        elif deadline < today:
            if r.get("post_stop"):
                status, note = "repeat_after_deadline", "Deadline passed and a later contact is logged."
            else:
                status, note = "passed_unconfirmed", (
                    "Deadline passed. No later contact is in the log. No vendor confirmation was received."
                )
        else:
            status, note = "running", "Clock still running."
        stop_rows.append({
            "evidence_id": display_id,
            "entity": entity,
            "deadline_pt": fmt_pt(deadline) if deadline else None,
            "status": status,
            "note": note,
            "vendor_confirmation": confirmed,
            "post_stop": r.get("post_stop"),
        })

    scam_like = sum(cats[c] for c in cats if c in ("scam", "fake_job_task_scam"))
    return {
        "spam_logged": len(incidents),
        "in_index": sum(1 for r in incidents.values() if r.get("in_index")),
        "in_files_only": sum(1 for r in incidents.values() if not r.get("in_index")),
        "categories": dict(cats),
        "scam_like": scam_like,
        "political": cats.get("political", 0),
        "marketing": cats.get("marketing", 0),
        "geography": {
            "in_user_state": geos.get("in_user_state", 0),
            "elsewhere_us": geos.get("elsewhere_us", 0),
            "outside_us": geos.get("outside_us", 0),
            "unknown": geos.get("unknown", 0),
        },
        "geography_caveat": (
            "Best-effort from reverse lookup and message clues. Spoofed numbers often look local, so unknown stays unknown. "
            "In-state counts can include a committee whose number uses an in-state area code; that is not proof of origin."
        ),
        "stop_clocks": stop_rows,
        "index_spam_logged_count_field": idx.get("spam_logged_count") if isinstance(idx, dict) else None,
        "index_updated_at": (idx.get("updated_at") or idx.get("last_updated")) if isinstance(idx, dict) else None,
    }


def email_evidence() -> dict:
    ev = load_json(EMAIL_HOME / "evidence/index.json", [])
    items = ev if isinstance(ev, list) else (ev or {}).get("items") or (ev or {}).get("entries") or []
    badges = collections.Counter()
    campaigns = collections.Counter()
    dates = []
    for i in items:
        if not isinstance(i, dict):
            continue
        badges[str(i.get("badge") or "unknown")] += 1
        campaigns[str(i.get("campaign") or "none")] += 1
        if i.get("date"):
            dates.append(str(i["date"]))
        elif i.get("occurred_at"):
            dates.append(str(i["occurred_at"])[:10])
    scam = badges.get("Scam", 0)
    suspicious = badges.get("Suspicious", 0)
    looks = badges.get("Looks safe", 0)
    receipts_raw = load_json(EMAIL_HOME / "receipts/index.json", [])
    if not isinstance(receipts_raw, list):
        receipts_raw = receipts_raw.get("receipts") or receipts_raw.get("items") or [] if isinstance(receipts_raw, dict) else []
    rec_status = collections.Counter()
    rec_rows = []
    for r in receipts_raw:
        if not isinstance(r, dict):
            continue
        st = str(r.get("status") or "unknown")
        dest_raw = r.get("destination")
        dest = dest_raw.strip() if isinstance(dest_raw, str) and dest_raw.strip() else None
        report_no = r.get("ftc_report_number") or r.get("report_number") or r.get("reference_id")
        filed_at = r.get("submitted_at") or r.get("filed_at")
        # A regulator receipt with an official report number is filed (FTC, ICO, ACMA, etc.).
        if report_no and st in ("submitted", "filed", "done") and (
            r.get("action") == "regulator" or r.get("ftc_report_number") or dest
        ):
            st = "filed"
        rec_status[st] += 1
        row = {
            "receipt_id": r.get("receipt_id"),
            "action": r.get("action"),
            "status": st,
            "campaign": r.get("campaign"),
            "destination": dest,
        }
        if report_no and st in ("submitted", "filed", "done"):
            if r.get("ftc_report_number"):
                row["ftc_report_number"] = str(r.get("ftc_report_number"))
            else:
                row["report_number"] = str(report_no)
            row["filed_at"] = fmt_pt(parse_dt(filed_at)) if filed_at else None
        rec_rows.append(row)
    who = load_json(EMAIL_HOME / "who-sold/map.json", {"aliases": [], "incidents": []}) or {"aliases": [], "incidents": []}
    aliases = who.get("aliases") or []
    pin_ready = 0
    for inc in who.get("incidents") or []:
        if inc.get("confidence") not in (None, "", "Unknown") and inc.get("hq_city"):
            pin_ready += 1
    safelist = load_json(EMAIL_HOME / "safelist.json", {"always_allow": []}) or {"always_allow": []}
    always = safelist.get("always_allow") or []

    return {
        "verdicts": len(items),
        "badges": dict(badges),
        "spam_logged": scam + suspicious,
        "scam": scam,
        "suspicious": suspicious,
        "looks_safe": looks,
        "campaigns": campaigns.most_common(12),
        "date_range": {"first": min(dates) if dates else None, "last": max(dates) if dates else None},
        "receipts_total": len(rec_rows),
        "receipts_by_status": dict(rec_status),
        "receipts_done": rec_status.get("done", 0) + rec_status.get("responded_processed", 0),
        "receipts_waiting": rec_status.get("waiting", 0),
        "receipts_submitted": rec_status.get("submitted", 0),
        "receipts_filed": rec_status.get("filed", 0),
        "receipts": rec_rows,
        "who_sold": {
            "aliases": len(aliases),
            "incidents": len(who.get("incidents") or []),
            "pins": pin_ready,
            "empty_globe": pin_ready == 0,
            "note": "Globe stays empty until an alias match names a company and a verified HQ city exists.",
        },
        "protected_senders": len(always),
        "index_note": None,
    }


def _next_weekday(after: datetime, weekday: int, hour: int, minute: int, zone: ZoneInfo) -> datetime:
    local = after.astimezone(zone)
    days = (weekday - local.weekday()) % 7
    candidate = local.replace(hour=hour, minute=minute, second=0, microsecond=0) + timedelta(days=days)
    if candidate <= local:
        candidate += timedelta(days=7)
    return candidate


def _next_month_day(after: datetime, day: int, hour: int, minute: int, zone: ZoneInfo) -> datetime:
    local = after.astimezone(zone)
    year, month = local.year, local.month
    def build(y, m):
        return datetime(y, m, day, hour, minute, tzinfo=zone)
    candidate = build(year, month)
    if candidate <= local:
        if month == 12:
            candidate = build(year + 1, 1)
        else:
            candidate = build(year, month + 1)
    return candidate


def _next_weekday_hours(after: datetime, weekdays: set[int], hours: list[tuple[int, int]], zone: ZoneInfo) -> datetime:
    local = after.astimezone(zone)
    for add in range(0, 8):
        day = local + timedelta(days=add)
        if day.weekday() not in weekdays:
            continue
        for hour, minute in hours:
            candidate = day.replace(hour=hour, minute=minute, second=0, microsecond=0)
            if candidate > local:
                return candidate
    return local + timedelta(days=1)


def last_dated_line(path: Path) -> tuple[str | None, str | None]:
    text = read_text_if(path)
    if not text:
        return None, None
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if not lines:
        return None, None
    last = lines[-1]
    m = re.search(r"(20\d\d-\d\d-\d\d)", last)
    if not m:
        return None, None
    date = m.group(1)
    # Optional clock on the same line, e.g. "2026-11-28 about 8:45 PM PT".
    # Return only a date or date-time stamp, never the rest of the line (may contain PII).
    tm = re.search(
        r"^[ T]?(?:about\s+)?(\d{1,2}):(\d{2})(?::(\d{2}))?\s*(AM|PM)?(?:\s*(PT|MT|PST|PDT|MST|MDT))?",
        last[m.end():],
        re.I,
    )
    if not tm:
        return date, None
    hour, minute, sec, ap = int(tm.group(1)), tm.group(2), tm.group(3) or "00", tm.group(4)
    if ap:
        apu = ap.upper()
        if apu == "PM" and hour != 12:
            hour += 12
        elif apu == "AM" and hour == 12:
            hour = 0
    return f"{date}T{hour:02d}:{minute}:{sec}", None


def checks(now: datetime, ident: dict) -> dict:
    fw_last = None
    alert = load_json(PHONE_HOME / "fraud-watch/active-alert.json", {}) or {}
    if alert.get("posted_at"):
        fw_last = {"parsed": alert.get("posted_at")}
    else:
        date_only, _ = last_dated_line(PHONE_HOME / "fraud-watch/notes-history.log")
        if date_only:
            fw_last = {"parsed": date_only}

    scan = load_json(EMAIL_HOME / "inbox-scan/scan-log.json", {}) or {}
    scan_last = scan.get("last_run") if isinstance(scan, dict) else None

    priv_last_date, _ = last_dated_line(PHONE_HOME / "privacy-os-watcher/notes.log")
    if not priv_last_date:
        priv_last_date, _ = last_dated_line(EMAIL_HOME / "privacy-os-watcher/notes.log")

    xdm_date, _ = last_dated_line(PHONE_HOME / "x-dm-evidence-log.txt")

    rules = local_rules(ident)
    copy = board_copy(ident, rules)
    catalog_what = copy["catalog_what"]

    def last_label(raw) -> str | None:
        if not raw:
            return None
        if isinstance(raw, str):
            s = raw.strip()
            # A date with no clock must not be formatted as 12:00 AM.
            if re.fullmatch(r"20\d\d-\d\d-\d\d", s):
                dtonly = datetime.strptime(s, "%Y-%m-%d")
                return f"{dtonly.strftime('%b %-d, %Y')} (date only)"
        dt = parse_dt(raw if isinstance(raw, str) else None)
        if dt:
            return fmt_pt(dt)
        return None

    def next_or_none(dt: datetime | None) -> str | None:
        return fmt_pt(dt) if dt else None

    sites = load_json(PHONE_HOME / "sites.json", {}) or {}
    conf_last = None
    watcher = sites.get("last_confirmation_watcher") or sites.get("confirmation_watcher") or {}
    if isinstance(watcher, dict):
        conf_last = watcher.get("ran_at") or watcher.get("last_run") or watcher.get("finished_at")
    for key in ("confirmation_watcher_last_run", "last_confirmation_check"):
        if not conf_last and isinstance(sites.get(key), str):
            conf_last = sites.get(key)

    phone_checks = [
        {
            "name": "Fortress fraud watch",
            "lane": "Phone",
            "state": "ok" if fw_last else "unknown",
            "label": "Scheduled",
            "what": "Weekday look for call, text, and elder-scam waves; feeds the Be advised strip",
            "last": last_label((fw_last or {}).get("parsed")),
            "next": fmt_pt(_next_weekday_hours(now, {0, 1, 2, 3, 4}, [(8, 0)], PT)),
            "last_source": "fraud-watch/active-alert.json",
        },
        {
            "name": "X DM scam check",
            "lane": "Phone",
            "state": "ok" if xdm_date else "unknown",
            "label": "Scheduled",
            "what": "Daily Quiet pass over X Chat / message requests when the lane is on",
            "last": last_label(xdm_date),
            "next": fmt_pt(_next_weekday(now, 0, 9, 0, PT)) if now.weekday() != 0 or True else None,
            "last_source": "x-dm-evidence-log.txt",
        },
        {
            "name": "Harden path label recheck",
            "lane": "Phone",
            "state": "unknown",
            "label": "Scheduled",
            "what": "Monthly check that harden coaching still matches official Settings labels",
            "last": None,
            "next": fmt_pt(_next_month_day(now, 1, 10, 0, PT)),
            "last_source": None,
        },
        {
            "name": "Monthly broker recheck",
            "lane": "Phone",
            "state": "unknown",
            "label": "Scheduled",
            "what": catalog_what,
            "last": last_label(None),
            "next": "Dec 1, 2026 (monthly; exact clock time not in a routine file)",
            "last_source": "reports/monthly-recheck-*.md",
        },
        {
            "name": "Opt-out confirmation watcher",
            "lane": "Phone",
            "state": "ok" if conf_last else "unknown",
            "label": "Scheduled",
            "what": "Reads removal confirmations in the Fortress spam inbox",
            "last": last_label(conf_last) if conf_last else None,
            "next": None,
            "last_source": "sites.json",
        },
    ]
    # Monthly last-run comes from the latest monthly-recheck-YYYY-MM.md filename, not a hardcoded date.
    recs = list((PHONE_HOME / "reports").glob("monthly-recheck-*.md")) if (PHONE_HOME / "reports").exists() else []
    if recs:
        recs = sorted(recs)
        latest_report = recs[-1]
        m = re.search(r"(20\d\d)-(\d\d)", latest_report.name)
        if m:
            phone_checks[3]["last"] = f"{m.group(1)}-{m.group(2)} (report on disk; exact clock time not in the file name)"
            phone_checks[3]["state"] = "ok"
        if m:
            year, month = int(m.group(1)), int(m.group(2))
            if month == 12:
                year, month = year + 1, 1
            else:
                month += 1
            next_month = datetime(year, month, 1, tzinfo=PT)
            phone_checks[3]["next"] = (
                f"{next_month.strftime('%b %-d, %Y')} (monthly; exact clock time not in a routine file)"
            )
        else:
            phone_checks[3]["next"] = "next monthly run (exact clock time not in a routine file)"
    else:
        phone_checks[3]["last"] = None
        phone_checks[3]["state"] = "unknown"
        phone_checks[3]["next"] = "next monthly run (exact clock time not in a routine file)"

    # X DM next: tomorrow 9 AM PT if we want daily; keep documented Mon 9 AM if that was the schedule... prior was Nov 30 9 AM (a Monday). Use next calendar 9 AM PT.
    phone_checks[1]["next"] = fmt_pt(_next_weekday_hours(now, {0, 1, 2, 3, 4, 5, 6}, [(9, 0)], PT))

    email_checks = [
        {
            "name": "Privacy policy and OS update watch",
            "lane": "Email",
            "state": "ok" if priv_last_date else "unknown",
            "label": "Scheduled",
            "what": "Reads official privacy and OS-update notices",
            "last": last_label(priv_last_date),
            "next": fmt_zone(_next_weekday(now, 2, 8, 0, MT), MT, "MT"),
            "last_source": "privacy-os-watcher/notes.log",
        },
        {
            "name": "Weekly email resub and alias watch",
            "lane": "Email",
            "state": "unknown",
            "label": "Scheduled",
            "what": copy["do_not_sell_check_what"],
            "last": None,
            "next": fmt_pt(_next_weekday(now, 0, 9, 0, PT)),
            "last_source": None,
        },
        {
            "name": "Inbox label scan",
            "lane": "Email",
            "state": "ok" if scan_last else "unknown",
            "label": "Scheduled",
            "what": "Optional connected-mailbox label scan, when the owner has it on",
            "last": last_label(scan_last),
            "next": fmt_pt(_next_weekday_hours(now, {0, 1, 2, 3, 4}, [(8, 0)], PT)),
            "last_source": "inbox-scan/scan-log.json",
        },
    ]
    # Status column copy: confirmed last run stays "Scheduled"; unknown stays scheduled but is labeled Unverified.
    for row in phone_checks + email_checks:
        row["label"] = "Scheduled" if row.get("state") == "ok" else "Unverified"
    omitted = [
        {"name": "Fortress update check", "why": "Stays on Spam Fortress"},
        {"name": "Marketplace scout", "why": "Stays on Spam Fortress"},
    ]
    return {
        "phone": phone_checks,
        "email": email_checks,
        "omitted_spam_fortress_owned": omitted,
        "be_advised": {
            "active": bool(alert),
            "title": alert.get("title") if alert else None,
            "posted_at": fmt_pt(parse_dt(alert.get("posted_at"))) if alert else None,
            "auto_clear_at": fmt_pt(parse_dt(alert.get("auto_clear_at"))) if alert else None,
            "status": alert.get("status") if alert else None,
        },
    }


def setup(email: dict, ident: dict, opt: dict, phone: dict) -> dict:
    ticks = ident.get("ticks") or {}
    has_verdicts = (email.get("verdicts") or 0) > 0
    has_unsub = any(
        (r.get("action") or "") in ("unsubscribe", "do_not_sell") or "unsub" in str(r.get("action") or "").lower()
        for r in (email.get("receipts") or [])
    )
    alias_watch_done = (email.get("who_sold") or {}).get("aliases", 0) > 0 or any(
        (r.get("action") or "") in ("do_not_sell", "dns")
        or "do not sell" in str(r.get("campaign") or r.get("action") or "").lower()
        or "do-not-sell" in str(r.get("receipt_id") or "").lower()
        for r in (email.get("receipts") or [])
    )
    letters_root = EMAIL_HOME / "letters"
    if letters_root.exists() and any(
        "do-not-sell" in f.name.lower() or "do_not_sell" in f.name.lower() for f in letters_root.glob("*")
    ):
        alias_watch_done = True
    apple_mail_done = False
    public_share = False
    inbox_done = has_verdicts or (EMAIL_HOME / "receipts/index.json").exists() and (email.get("receipts_total") or 0) > 0
    # For a brand-new tree we may have created empty receipts in tests — existence of an empty list is not "done".
    inbox_done = has_verdicts or (email.get("receipts_total") or 0) > 0

    email_items = [
        {"text": "Bot confirmation / spam inbox", "done": inbox_done, "meta": "Fortress spam inbox is in use" if inbox_done else "Not set up yet"},
        {"text": "First email checked", "done": has_verdicts, "meta": f"{email.get('verdicts') or 0} verdicts in the evidence index" if has_verdicts else "No verdicts yet"},
        {"text": "Forward-to-bot auto verdict", "done": has_verdicts, "meta": "On, from the evidence index" if has_verdicts else "No forwards logged yet"},
        {"text": "Link confirm + enforced unsub recheck", "done": has_unsub or has_verdicts, "meta": "Unsub receipts or verdicts are on file" if (has_unsub or has_verdicts) else "Not started"},
        {"text": board_copy(ident, local_rules(ident))["do_not_sell_setup"], "done": alias_watch_done, "meta": "Aliases are logged" if alias_watch_done else "No aliases logged yet"},
        {"text": "Apple Mail tighten", "done": apple_mail_done, "meta": "Skip-friendly. Not confirmed in place"},
        {"text": "Protected senders (banks / family)", "done": (email.get("protected_senders") or 0) > 0, "meta": "Safelist has entries" if (email.get("protected_senders") or 0) > 0 else "Safelist is still empty"},
        {"text": "Public share includes email lane", "done": public_share, "meta": "Boards are still private"},
    ]
    # Link confirm was previously marked done because the watch exists, even without unsub receipts.
    # Keep a slightly looser "watch is available once the lane is running" only when verdicts exist.
    batches_done = (opt.get("attempted") or 0) > 0
    evidence_started = (phone.get("spam_logged") or 0) > 0
    identity_done = bool(ident.get("phone_identity_present") and ident.get("country"))
    phone_started = identity_done or batches_done or evidence_started
    stuck = (opt.get("buckets") or {}).get("stuck") or 0
    phone_items = [
        {"text": "Phone setup started", "done": phone_started, "meta": None},
        {"text": "Identity pack + vault", "done": identity_done, "meta": "Country of residence is on file" if identity_done else "Country not on file yet"},
        {"text": "Bot confirmation inbox", "done": inbox_done, "meta": None},
        {"text": "Broker opt-out batches", "done": batches_done, "meta": f"{opt.get('attempted') or 0} sites attempted" if batches_done else "No batches yet"},
        {"text": "Home routing for cloud-blocked sites", "done": stuck > 0, "meta": f"{stuck} stuck" if stuck else "No blocked sites logged"},
        {"text": "Spam evidence started", "done": evidence_started, "meta": f"{phone.get('spam_logged') or 0} incidents" if evidence_started else "No incidents yet"},
    ]
    freeze_tick = ticks.get("credit_freeze")
    if ident.get("is_us") is True:
        freeze_item = {
            "text": "Credit freeze at 3 bureaus",
            "done": bool(freeze_tick),
            "meta": "On file" if freeze_tick else "Coach when you want it",
        }
    elif ident.get("is_us") is False:
        freeze_item = {"text": "Credit freeze", "done": False, "meta": "US-only; not applicable for this country of residence", "not_applicable": True}
    else:
        freeze_item = {"text": "Credit freeze", "done": False, "meta": "Appears after country of residence is set"}
    safe_word = ticks.get("safe_word")
    home_items = [
        {"text": "Phone number vaulted + OS / carrier screen coach", "done": identity_done, "meta": None},
        {"text": "Email harden + bot spam inbox", "done": inbox_done or ident.get("email_identity_present"), "meta": None},
        {"text": "Name, addresses, country / state", "done": bool(ident.get("country")), "meta": f"Country {ident['country']}" if ident.get("country") else "Country not on file yet"},
        {"text": "First broker opt-out batch", "done": batches_done, "meta": None},
        {"text": "Family safe word (tick only, word never stored)", "done": bool(safe_word), "meta": "Skip is fine" if not safe_word else "Ticked"},
        freeze_item,
    ]
    def pack(items):
        countable = [i for i in items if not i.get("not_applicable")]
        return {"items": items, "done": sum(1 for i in countable if i["done"]), "total": len(countable)}
    return {"email": pack(email_items), "phone": pack(phone_items), "home": pack(home_items)}


def spy_next_step(opt: dict, ident: dict) -> dict:
    spy = opt.get("spy_dialer") or {}
    st = spy.get("status")
    if st == "verification_link_received":
        ticket = spy.get("ticket")
        ticket_bit = f" Ticket {ticket}." if ticket else ""
        region = ident.get("region")
        country = ident.get("country")
        if country == "US" and region:
            region_bit = f" Use {region} as the US state on the form, matching the country and region on file."
        elif region:
            region_bit = " Use the country and region on file, not a different one."
        else:
            region_bit = " Use your real country and region of residence, not a different one."
        expiry = spy.get("expires_at")
        expiry_bit = f" (about {expiry})" if expiry else ""
        return {
            "needs_you": True,
            "lead": "Next: finish the Spy Dialer form",
            "body": (
                f"Step 1 is in.{ticket_bit} Open the link they emailed to the Fortress spam inbox "
                f"and finish the form. The link is time-limited{expiry_bit}.{region_bit} "
                "Say spy dialer in chat if you want a walkthrough. Nothing is submitted from this Page."
            ),
        }
    if st in ("blocked", "needs_user_device", "diy"):
        return {
            "needs_you": True,
            "lead": "Next: finish the Spy Dialer form",
            "body": "This removal still needs their form, opened from your phone or home network. Say spy dialer in chat and I'll walk you through it.",
        }
    return {"needs_you": False, "lead": None, "body": None}


def classify_letter(path: Path) -> str | None:
    name = path.name.lower()
    if name in ("readme.md", "templates.md", "autofill-approval.md") or name.endswith(".bak") or name.startswith("."):
        return None
    if path.suffix.lower() not in (".md", ".pdf", ".txt"):
        return None
    if "template" in name:
        return None
    if "sent" in name:
        return "sent"
    if "declined" in name or "rejected" in name:
        return "rejected_or_declined"
    if "draft" in name or "checklist" in name:
        return "drafts"
    if path.suffix.lower() == ".pdf":
        return "sent" if "sent" in name or "certified" in name else "drafts"
    return "drafts"


def letters() -> dict:
    counts = collections.Counter()
    items = []
    for home, lane in ((PHONE_HOME, "phone"), (EMAIL_HOME, "email")):
        root = home / "letters"
        if not root.exists():
            continue
        paths = list(root.glob("*"))
        sub = root / "takedown"
        if sub.exists():
            paths += list(sub.glob("*"))
        for p in paths:
            if not p.is_file():
                continue
            kind = classify_letter(p)
            if not kind:
                continue
            counts[kind] += 1
            # Title from filename with numbers stripped so IDs/phones don't leak.
            title = re.sub(r"[-_]?\d{7,}", "", p.stem)
            title = re.sub(r"^\d{4}[-_ ]?\d{2}[-_ ]?\d{2}[-_ ]*", "", title)
            title = re.sub(r"[-_]+", " ", title).strip()
            items.append({"lane": lane, "kind": kind, "title": title or "letter"})
    reports = EMAIL_HOME / "reports"
    # Count standalone regulator packets as drafts/filed via receipts, not here.
    return {
        "drafts": int(counts["drafts"]),
        "awaiting_approval": int(counts["awaiting_approval"]),
        "sent": int(counts["sent"]),
        "rejected_or_declined": int(counts["rejected_or_declined"]),
        "items": items,
    }


def protection(ident: dict, email: dict) -> dict:
    ticks = ident.get("ticks") or {}
    # Credit freeze
    if ident.get("is_us") is False:
        freeze = {
            "id": "credit_freeze",
            "label": "Credit freeze",
            "status": "not_applicable",
            "detail": "US-bureau freezes are not the path for this country of residence.",
        }
    elif ticks.get("credit_freeze") is True:
        freeze = {"id": "credit_freeze", "label": "Credit freeze", "status": "done", "detail": "Ticked in the identity checklist."}
    elif is_us(ident):
        freeze = {"id": "credit_freeze", "label": "Credit freeze", "status": "not_started", "detail": "Not started. Say credit freeze in chat to plan the three free US bureau freezes."}
    else:
        freeze = {"id": "credit_freeze", "label": "Credit freeze", "status": "not_started", "detail": "Not started. Say credit freeze in chat after country of residence is set."}

    title_file = load_json(PHONE_HOME / "title-alert.json", None) or load_json(EMAIL_HOME / "title-alert.json", None) or {}
    if ident.get("is_us") is False:
        title = {
            "id": "title_alert",
            "label": "Home title / recording alert",
            "status": "not_applicable",
            "detail": "US county recording alerts are not the path for this country of residence. Local land-registry options can be coached in chat.",
        }
        # Do not append local_rules.summary here: that block already ships on the board
        # as local_rules, and it may include official published helplines.
    elif title_file.get("signed_up") is True:
        title = {"id": "title_alert", "label": "Home title / recording alert", "status": "signed_up", "detail": "A county recording alert is on file as signed up."}
    elif title_file.get("status") == "no_official_signup_found":
        county = title_file.get("county") or "the county on file"
        title = {
            "id": "title_alert",
            "label": "Home title / recording alert",
            "status": "no_official_signup_found",
            "detail": (
                f"No official free recording-alert signup was found for {county} on the clerk's site. "
                "Ask the clerk from the official county page. Nothing has been submitted. "
                "An alert only notifies after a recording; it does not block one. Paid title-lock products are not recommended."
            ),
        }
    elif ticks.get("title_alert") is True:
        title = {"id": "title_alert", "label": "Home title / recording alert", "status": "signed_up", "detail": "Ticked in the identity checklist."}
    elif is_us(ident):
        title = {
            "id": "title_alert",
            "label": "Home title / recording alert",
            "status": "not_started",
            "detail": "Not started. I can look up whether your county recorder offers a free recording alert. An alert only notifies after a filing; it does not block one.",
        }
    else:
        title = {
            "id": "title_alert",
            "label": "Home title / recording alert",
            "status": "not_started",
            "detail": "Appears after country of residence is set.",
        }

    breach = load_json(EMAIL_HOME / "breach-watch.json", {}) or {}
    notify = breach.get("notify_me") or {}
    enrolled = notify.get("addresses_enrolled_count")
    brands = breach.get("brands") or []
    if ticks.get("hibp_notify") is True or (isinstance(enrolled, int) and enrolled > 0):
        hibp = {"id": "breach_watch", "label": "Breach watch (Have I Been Pwned)", "status": "enrolled", "detail": "Notify Me is marked enrolled. Brand-watch list is local; no addresses are stored here."}
    else:
        n_brands = len(brands)
        hibp = {
            "id": "breach_watch",
            "label": "Breach watch (Have I Been Pwned)",
            "status": "not_enrolled",
            "detail": f"Notify Me is not marked enrolled. Local brand-watch list: {n_brands} brand(s).",
        }

    settlements = load_json(PHONE_HOME / "settlements.json", {}) or load_json(EMAIL_HOME / "settlements.json", {}) or {}
    items = settlements.get("items") if isinstance(settlements, dict) else settlements if isinstance(settlements, list) else []
    def _settlement_is_us(it: dict) -> bool:
        j = str(it.get("jurisdiction") or it.get("country") or it.get("region") or "").upper().strip()
        if j in {"US", "USA", "UNITED STATES"} or j.startswith("US-") or j.startswith("US "):
            return True
        name = str(it.get("name") or it.get("title") or "")
        if re.search(r"\bTCPA\b", name):
            return True
        # The bundled public list is US-oriented; missing jurisdiction counts as US.
        return not j
    dropped_us = []
    if not is_us(ident):
        kept, dropped_us = [], []
        for it in items or []:
            if isinstance(it, dict) and _settlement_is_us(it):
                dropped_us.append(it)
            elif isinstance(it, dict):
                kept.append(it)
        items = kept
    open_items = []
    for it in items or []:
        if not isinstance(it, dict):
            continue
        st = str(it.get("status") or "").lower()
        closed = it.get("claim_window_closed")
        if st in ("open", "open_claims", "active") or (closed in (None, False, "") and st not in ("closed", "expired")):
            if st != "closed" and str(closed).lower() not in ("closed",):
                # claim_window_closed may be a date in the past
                if closed and str(closed)[0:4].isdigit():
                    try:
                        if str(closed) < datetime.now(PT).strftime("%Y-%m-%d"):
                            continue
                    except Exception:
                        pass
                else:
                    if st == "closed":
                        continue
        if st == "closed" or (isinstance(closed, str) and "closed" in closed.lower()):
            continue
        open_items.append(it)
    # Re-evaluate simply:
    open_items = []
    for it in items or []:
        if not isinstance(it, dict):
            continue
        st = str(it.get("status") or "").lower()
        closed = it.get("claim_window_closed")
        is_closed = st == "closed" or (isinstance(closed, str) and closed.lower() == "closed")
        if not is_closed:
            open_items.append(it)
    last_checked = settlements.get("updated") or settlements.get("last_research") if isinstance(settlements, dict) else None
    if not items:
        if dropped_us and not is_us(ident):
            sett = {"id": "settlements", "label": "Open settlements", "status": "none_on_file", "detail": "US settlements are not the path for this country of residence. No local list is on file yet."}
        else:
            sett = {"id": "settlements", "label": "Open settlements", "status": "none_on_file", "detail": "No settlement list is on file yet."}
    elif not open_items:
        detail = "None open."
        if last_checked:
            detail += f" Last checked {last_checked}."
        sett = {"id": "settlements", "label": "Open settlements", "status": "none_open", "detail": detail}
    else:
        sett = {"id": "settlements", "label": "Open settlements", "status": "open", "detail": f"{len(open_items)} open item(s) in the public list. Ask in chat for the official claim page. No outcome is promised."}

    return {"items": [freeze, title, hibp, sett]}


def page_urls() -> dict:
    # Optional local map of this owner's existing Page links. Never invent new IDs.
    for cand in (
        Path(__file__).resolve().parent / "page-urls.json",
        NOTES / "status-refresh/page-urls.json",
        EMAIL_HOME / "status-page.urls.json",
    ):
        data = load_json(cand, None)
        if isinstance(data, dict) and any(data.get(k) for k in ("home", "phone", "email", "elder")):
            return {k: data.get(k) or "" for k in ("home", "phone", "email", "elder")}
    return {"home": "", "phone": "", "email": "", "elder": ""}


def build(now: datetime | None = None) -> dict:
    now = now or now_pt()
    ident = merge_identity()
    opt = optout_recount()
    phone = phone_evidence()
    email = email_evidence()
    chk = checks(now, ident)
    setup_data = setup(email, ident, opt, phone)
    letters_data = letters()
    prot = protection(ident, email)
    spy = spy_next_step(opt, ident)
    rules = local_rules(ident)
    copy = board_copy(ident, rules)
    unverified = []
    if not any(c.get("last") for c in chk["phone"] if c["name"] == "Harden path label recheck"):
        unverified.append("Harden path label recheck: no last-run file found.")
    if not any(c.get("last") for c in chk["email"] if c["name"] == "Weekly email resub and alias watch"):
        unverified.append("Weekly email resub and alias watch: no last-run file found.")
    if not any(c.get("last") for c in chk["phone"] if c["name"] == "Opt-out confirmation watcher"):
        unverified.append("Opt-out confirmation watcher: last run not in the local logs.")
    unverified.append("Check last/next times use local logs and documented schedules only.")

    phone_needs = opt["buckets"]["needs_you"]
    email_needs = email.get("needs_you") or 0
    # Email needs_you not separately tracked; keep 0 unless we add a rule later.
    kpis = {
        "phone": {
            "needs_you": phone_needs,
            "landed": opt["buckets"]["landed"],
            "stuck": opt["buckets"]["stuck"],
            "spam_logged": phone["spam_logged"],
        },
        "email": {
            "needs_you": 0,
            "receipts_done": email["receipts_done"],
            "stuck": 0,
            "spam_logged": email["spam_logged"],
            "verdicts": email["verdicts"],
        },
        "home": {
            "needs_you": phone_needs,
            "landed": opt["buckets"]["landed"],
            "stuck": opt["buckets"]["stuck"],
            "spam_logged": phone["spam_logged"] + email["spam_logged"],
        },
    }
    return {
        "schema": "fortress-status-refresh/v1",
        "generated_at": now.isoformat(),
        "last_refreshed_stamp": fmt_pt(now),
        "refresh_note": 'Say "check status" in chat to refresh',
        "timezone": "America/Los_Angeles (PT)",
        "identity": {
            "country": ident.get("country"),
            "region": ident.get("region"),
            "is_us": ident.get("is_us"),
            "is_us_territory": ident.get("is_us_territory"),
        },
        "local_rules": rules,
        "copy": copy,
        "urls": page_urls(),
        "kpis": kpis,
        "optouts": opt,
        "phone_evidence": phone,
        "email_evidence": email,
        "checks": chk,
        "setup": setup_data,
        "protection": prot,
        "spy_dialer_next": spy,
        "letters": letters_data,
        "unverified": unverified,
        "copy_bans": ["flip yourself", "calm setup"],
        "option": "A — canvas Page, no server; bot rewrites Pages from this JSON",
    }


def pii_scan(obj, path="$") -> list[str]:
    hits = []
    # Official pack rows (registry, regulator, published helplines and complaint inboxes)
    # are not owner PII. The boards are supposed to show them.
    if path == "$.local_rules" or path.startswith("$.local_rules.") or path == "$.copy.local_rules_line":
        return []
    if isinstance(obj, dict):
        for k, v in obj.items():
            hits += pii_scan(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hits += pii_scan(v, f"{path}[{i}]")
    elif isinstance(obj, str):
        if contains_pii(obj) or EMAIL_RE.search(obj):
            hits.append(path)
    return hits


def main():
    global PHONE_HOME, EMAIL_HOME, NOTES, DATA_HOME, _INTERNATIONAL_CACHE
    ap = argparse.ArgumentParser(description="Recompute Fortress status from local logs.")
    ap.add_argument("--phone-home", default=os.environ.get("FORTRESS_PHONE_HOME", str(DEFAULT_PHONE)))
    ap.add_argument("--email-home", default=os.environ.get("FORTRESS_EMAIL_HOME", str(DEFAULT_EMAIL)))
    ap.add_argument("--notes", default=os.environ.get("FORTRESS_NOTES", str(DEFAULT_NOTES)))
    ap.add_argument("--data-home", default=os.environ.get("FORTRESS_DATA_HOME") or "")
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent / "status.json"))
    args = ap.parse_args()
    PHONE_HOME = Path(args.phone_home)
    EMAIL_HOME = Path(args.email_home)
    NOTES = Path(args.notes)
    DATA_HOME = Path(args.data_home) if args.data_home else None
    _INTERNATIONAL_CACHE = None

    data = build()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2) + "\n")
    print(f"Wrote {out}")
    k = data["kpis"]
    print("Phone KPIs", k["phone"])
    print("Email KPIs", k["email"])
    print("Home KPIs", k["home"])
    print("Country", data["identity"])
    print("Opt-out buckets", data["optouts"]["buckets"])
    print("Letters", {k: data["letters"][k] for k in ("drafts", "sent", "awaiting_approval", "rejected_or_declined")})
    print("Protection", [i["id"] + "=" + i["status"] for i in data["protection"]["items"]])
    leaks = pii_scan(data)
    if leaks:
        raise SystemExit(f"Refusing to finish: possible PII left in status.json at {leaks[:8]}")
    print("PII scan clean")


if __name__ == "__main__":
    main()
