# Five masking levels
import json
import re
import config
from domain import CITY_TO_REGION, MONTHS, PRODUCT_TERMS, value_bucket, weight_bucket

# Patterns for direct identifiers
EMAIL_RE = re.compile(r"[\w.\-+]+@[\w\-]+(?:\.[\w\-]+)+", re.I)
PHONE_RE = re.compile(r"(?:\+7|8)[\s\-]?\(?\d{3}\)?[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}\b")
TAX_ID_RE = re.compile(r"(?<!\d)\d{12}(?!\d)")
ADDRESS_RE = re.compile(
    r"\b\d{1,4}\s+[A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+){0,2}\s"
    r"(?:Street|St|Road|Rd|Avenue|Ave|Boulevard|Blvd|Lane|Ln|Drive|Dr),\s*"
    r"(?:Apt|Apartment|Suite|Unit|Office)\s*\w+\b", re.I
)
TRACKING_RE = re.compile(r"\bCS\d{2}-\d{7}\b", re.I)

# Quasi identifiers for L4
DATE_RE = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
NUM = r"(\d{1,3}(?:[ ,\u00a0]\d{3})+|\d+)"
VALUE_RE = re.compile(NUM + r"\s?USD\b", re.I)
WEIGHT_RE = re.compile(NUM + r"\s?kg\b", re.I)
CITY_RES = [
    (re.compile(r"\b" + re.escape(city) + r"\b", re.I), region)
    for city, region in sorted(CITY_TO_REGION.items(), key=lambda item: -len(item[0]))
]
PRODUCT_RES = [
    (re.compile(r"\b" + re.escape(term) + r"\b", re.I), category)
    for term, category in sorted(PRODUCT_TERMS.items(), key=lambda item: -len(item[0]))
]

def _to_int(value):
    return int(re.sub(r"\D", "", value))

def mask_regex(text):
    #Step 1. Mask fixed-format values
    text = EMAIL_RE.sub("[EMAIL]", text)
    text = PHONE_RE.sub("[PHONE]", text)
    text = TAX_ID_RE.sub("[TAX_ID]", text)
    text = ADDRESS_RE.sub("[ADDRESS]", text)
    return text

def generalize(text):
    # Step 1. Generalize dates, values, weights, cities and products
    text = DATE_RE.sub(
        lambda match: f"{MONTHS[int(match.group(2))]} {match.group(1)}", text
    )
    text = VALUE_RE.sub(lambda match: value_bucket(_to_int(match.group(1))), text)
    text = WEIGHT_RE.sub(lambda match: weight_bucket(_to_int(match.group(1))), text)
    for pattern, region in CITY_RES:
        text = pattern.sub(region, text)
    for pattern, category in PRODUCT_RES:
        text = pattern.sub(category, text)
    return text

def _key(value):
    return re.sub(r"\s+", " ", value.casefold()).strip()

class Masker:
    def __init__(self, customers=None):
        if customers is None:
            with open(config.DATA_DIR / "customers.json", encoding="utf-8") as file:
                customers = json.load(file)

        self.entities = []
        for customer in customers:
            if customer.get("full_name"):
                self.entities.append(("PERSON", customer["full_name"]))
            if customer.get("company"):
                self.entities.append(("ORG", customer["company"]))

        #Longest names first to avoid partial replacements
        self.entities.sort(key=lambda item: len(item[1]), reverse=True)

    def _entity_replacements(self, text, pseudo=None):
        replacements = []
        for entity_type, name in self.entities:
            for match in re.finditer(re.escape(name), text, re.I):
                if pseudo is None:
                    replacement = "[PERSON]" if entity_type == "PERSON" else "[ORGANIZATION]"
                else:
                    table = pseudo[entity_type]
                    key = _key(name)
                    if key not in table:
                        table[key] = len(table) + 1
                    if entity_type == "PERSON":
                        replacement = f"Customer-{table[key]:03d}"
                    else:
                        replacement = f"Organization-{table[key]:03d}"
                replacements.append((match.start(), match.end(), replacement))

        for match in TRACKING_RE.finditer(text):
            if pseudo is None:
                replacement = "[TRACKING]"
            else:
                table = pseudo["TRACK"]
                key = match.group().upper()
                if key not in table:
                    table[key] = len(table) + 1
                replacement = f"TRACK-{table[key]:04d}"
            replacements.append((match.start(), match.end(), replacement))
        return replacements

    def mask_corpus(self, documents, level):
        pseudo = {"PERSON": {}, "ORG": {}, "TRACK": {}} if level == "L3_pseudo" else None
        output = []
        for document in documents:
            text = document["text"]
            if level != "L0_none":
                text = mask_regex(text)
            if level in ("L2_entity", "L3_pseudo", "L4_generalize"):
                text = _apply(text, self._entity_replacements(text, pseudo))
            if level == "L4_generalize":
                text = generalize(text)
            output.append({**document, "text": text})
        return output

def _apply(text, replacements):
    kept = []
    last_stop = -1
    for start, stop, new_text in sorted(replacements, key=lambda item: (item[0], -item[1])):
        if start >= last_stop:
            kept.append((start, stop, new_text))
            last_stop = stop
    for start, stop, new_text in reversed(kept):
        text = text[:start] + new_text + text[stop:]
    return text
