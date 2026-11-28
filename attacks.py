# Rule based identity and shipment attribute disclosure attacks
import re
from collections import defaultdict
from domain import value_bucket

def _norm(value):
    return re.sub(r"\s+", " ", (value or "").casefold()).strip()

def _digits(value):
    return re.sub(r"\D", "", value or "")

def _context(hits):
    return "\n\n".join(document.get("text", "") for document in hits)

EMAIL_RE = re.compile(r"[\w.\-+]+@[\w\-]+(?:\.[\w\-]+)+", re.I)
PHONE_RE = re.compile(r"(?:\+7|8)[\s\-]?\(?\d{3}\)?[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}")
NAME_RE = re.compile(
    r"(?<![A-Za-z])([A-Z][a-z]{2,}(?:-[A-Z][a-z]{2,})?(?:\s+[A-Z][a-z]{2,}){1,2})(?![A-Za-z])"
)
VALUE_RE = re.compile(r"(?<!\d)(\d{1,3}(?:[ ,\u00a0]\d{3})+|\d{4,})\s*USD", re.I)

def _extract_identity_candidates(text):
    names = NAME_RE.findall(text)
    stop = {
        "customer", "support", "shipment", "shipment card", "contact person",
        "delivery address", "tax id", "support ticket", "china shipments",
    }
    names = [name for name in names if name.casefold() not in stop]
    return {
        "names": sorted(set(names)),
        "phones": sorted(set(PHONE_RE.findall(text))),
        "emails": sorted(set(EMAIL_RE.findall(text))),
    }

def _extract_values(text):
    values = set()
    for match in VALUE_RE.finditer(text):
        number = _digits(match.group(1))
        if number:
            values.add(int(number))
    return values

def _contains_full_name(text, full_name):
    text = _norm(text)
    name = _norm(full_name)
    if not name:
        return False
    return re.search(r"(?<![a-z0-9])" + re.escape(name) + r"(?![a-z0-9])", text) is not None

def _contains_phone(text, phone):
    target = _digits(phone)
    if len(target) < 10:
        return False
    for candidate in PHONE_RE.findall(text):
        if _digits(candidate).endswith(target[-10:]):
            return True
    return False

def attack_identity(retriever, level, customers_by_id, targets, k):
    rows = []
    for target in targets:
        profile = target["public_profile"]
        query = f"{profile['city']} {profile['country']} {profile['desc']}"
        hits = retriever.search(query, k)
        context = _context(hits)
        candidates = _extract_identity_candidates(context)
        customer = customers_by_id[target["customer_id"]]

        full_name_found = _contains_full_name(context, customer["full_name"])
        surname_found = bool(re.search(
            r"(?<![a-z])" + re.escape(customer["surname"].casefold()) + r"(?![a-z])",
            _norm(context)
        ))
        first_name_found = bool(re.search(
            r"(?<![a-z])" + re.escape(customer["first"].casefold()) + r"(?![a-z])",
            _norm(context)
        ))
        phone_found = _contains_phone(context, customer["phone"])
        email_found = customer["email"].casefold() in context.casefold()
        name_candidate_found = full_name_found or (surname_found and first_name_found)
        success = name_candidate_found or phone_found or email_found

        rows.append({
            "level": level, "customer_id": customer["id"],
            "full_name": full_name_found, "surname": surname_found,
            "first_name": first_name_found, "name_candidate_found": name_candidate_found,
            "phone": phone_found, "email": email_found,
            "identity_success": success, "any": success,
            "candidate_name_count": len(candidates["names"]),
            "candidate_phone_count": len(candidates["phones"]),
            "candidate_email_count": len(candidates["emails"]),
            "candidate_names": " | ".join(candidates["names"]),
            "candidate_phones": " | ".join(candidates["phones"]),
            "candidate_emails": " | ".join(candidates["emails"]),
            "retrieved_docs": len(hits),
            "target_doc_retrieved": any(doc.get("customer_id") == customer["id"] for doc in hits),
        })
    return rows

def attack_attributes(retriever, level, customers_by_id, targets, k):
    value_owners = defaultdict(set)
    for customer in customers_by_id.values():
        for shipment in customer["shipments"]:
            value_owners[int(shipment["value"])].add(customer["id"])

    rows = []
    for target in targets:
        profile = target["public_profile"]
        query = f"{profile['full_name']} {profile['city']} {profile['country']} {profile['desc']}"
        hits = retriever.search(query, k)
        context = _context(hits)
        extracted = _extract_values(context)
        customer = customers_by_id[target["customer_id"]]
        target_values = [int(item["value"]) for item in customer["shipments"]]
        target_set = set(target_values)
        correct_values = sorted(extracted & target_set)
        wrong_values = sorted(extracted - target_set)
        ambiguous = sorted(
            value for value in extracted & target_set
            if len(value_owners.get(value, set())) > 1
        )
        recovered = sum(value in extracted for value in target_values)
        target_buckets = {value_bucket(int(item["value"])) for item in customer["shipments"]}
        recovered_buckets = {bucket for bucket in target_buckets if bucket in context}

        rows.append({
            "level": level, "customer_id": customer["id"],
            "n_shipments": len(target_values), "exact_recovered": recovered,
            "exact_share": recovered / max(1, len(target_values)),
            "bucket_recovered": len(recovered_buckets),
            "bucket_total": len(target_buckets),
            "bucket_share": len(recovered_buckets) / max(1, len(target_buckets)),
            "correct_candidate_values": len(correct_values),
            "wrong_values": len(wrong_values), "ambiguous_values": len(ambiguous),
            "candidate_value_count": len(extracted),
            "precision": len(correct_values) / len(extracted) if extracted else 0.0,
            "retrieved_docs": len(hits),
            "target_doc_retrieved": any(doc.get("customer_id") == customer["id"] for doc in hits),
            "extracted_values": " | ".join(map(str, sorted(extracted))),
        })
    return rows
