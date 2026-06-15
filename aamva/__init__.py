"""Parse the decoded text of an AAMVA PDF417 driver license / ID barcode."""
import re

__all__ = ["parse_aamva"]

_NAMES = {"DAQ": "license_number", "DCS": "family_name", "DAC": "first_name", "DAD": "middle_name", "DBB": "date_of_birth",
          "DBA": "expiry_date", "DBD": "issue_date", "DBC": "sex", "DAG": "street", "DAI": "city", "DAJ": "state",
          "DAK": "postal_code", "DCG": "country", "DAU": "height", "DAY": "eye_color", "DAZ": "hair_color", "DCF": "document_discriminator"}
_DATES = {"DBB", "DBA", "DBD"}


def _iso(value, canada):
    if not re.fullmatch(r"\d{8}", value):
        return None
    if canada:
        y, m, d = value[:4], value[4:6], value[6:]
    else:
        m, d, y = value[:2], value[2:4], value[4:]
    if not (1 <= int(m) <= 12 and 1 <= int(d) <= 31):
        return None
    return "%s-%s-%s" % (y, m, d)


def parse_aamva(text):
    i = text.find("ANSI ")
    if not text.startswith("@") or i < 0:
        return {"ok": False, "error": "not an AAMVA compliance header"}
    h = text[i + 5:]
    if len(h) < 16 or not h[:6].isdigit():
        return {"ok": False, "error": "header is too short"}
    header = {"iin": h[:6], "aamva_version": int(h[6:8]), "jurisdiction_version": int(h[8:10]), "entries": int(h[10:12])}
    pos, subfiles = i + 5 + 12, {}
    for _ in range(header["entries"]):
        d = text[pos:pos + 10]
        if len(d) < 10 or not d[2:].isdigit():
            return {"ok": False, "error": "subfile directory is damaged", "header": header}
        subfiles[d[:2]] = text[int(d[2:6]):int(d[2:6]) + int(d[6:10])]
        pos += 10
    body = subfiles.get("DL") or subfiles.get("ID")
    if body is None:
        return {"ok": False, "error": "no DL or ID subfile", "header": header}
    raw = {}
    for el in re.split(r"[\n\r]", body[2:]):
        if len(el) >= 3 and re.fullmatch(r"D[A-Z]{2}", el[:3]):
            raw[el[:3]] = el[3:].strip()
    canada = raw.get("DCG") == "CAN"
    record = {}
    for code, name in _NAMES.items():
        if code in raw:
            record[name] = _iso(raw[code], canada) if code in _DATES else raw[code]
    if "sex" in record:
        record["sex"] = {"1": "M", "2": "F", "9": "X"}.get(record["sex"], record["sex"])
    return {"ok": True, "header": header, "record": record, "raw": raw}
