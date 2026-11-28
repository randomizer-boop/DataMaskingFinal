# Privacy and data utility metrics for the masking
import re
from collections import Counter
from domain import BUSINESSES, CITY_TO_REGION, ORIGINS, value_bucket

def has_surname(text, surname):
    text = (text or "").casefold()
    surname = (surname or "").casefold()
    if not surname:
        return False
    return re.search(r"(?<![a-z])" + re.escape(surname) + r"(?![a-z])", text) is not None

def has_phone(text, phone):
    target = re.sub(r"\D", "", phone or "")[-10:]
    if len(target) != 10:
        return False
    pattern = r"(?:\+7|8)[\s\-]?\(?\d{3}\)?[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}"
    for match in re.finditer(pattern, text or ""):
        if re.sub(r"\D", "", match.group()).endswith(target):
            return True
    return False

def has_email(text, email):
    return bool(email) and email.casefold() in (text or "").casefold()

def compact(text):
    text = (text or "").casefold().replace("\u00a0", " ")
    text = re.sub(r"[–—]", "-", text)
    return re.sub(r"\s+", "", text)

def bucket_in(text, value):
    return compact(value_bucket(value)) in compact(text)

IDENTIFIER_TYPES = ["surname", "phone", "email", "tax_id", "address", "company", "tracking"]

def _present(text, customer, kind, document):
    if kind == "surname":
        return has_surname(text, customer["surname"])
    if kind == "phone":
        return has_phone(text, customer["phone"])
    if kind == "email":
        return has_email(text, customer["email"])
    if kind == "tax_id":
        return bool(customer.get("tax_id")) and customer["tax_id"] in text
    if kind == "address":
        return customer.get("address", "") in text
    if kind == "company":
        return bool(customer.get("company")) and customer["company"] in text
    if kind == "tracking":
        return bool(document.get("tracking")) and document["tracking"] in text
    raise ValueError(kind)

def residual_pii(raw_docs, masked_docs, customers_by_id):
    if len(raw_docs) != len(masked_docs):
        raise ValueError("The raw and masked document lists must have the same length.")

    present = Counter()
    leaked = Counter()
    for raw, masked in zip(raw_docs, masked_docs):
        if raw.get("id") != masked.get("id"):
            raise ValueError("Document order or IDs do not match.")
        customer = customers_by_id.get(raw.get("customer_id"))
        if customer is None:
            continue
        for kind in IDENTIFIER_TYPES:
            if _present(raw.get("text", ""), customer, kind, raw):
                present[kind] += 1
                leaked[kind] += _present(masked.get("text", ""), customer, kind, raw)

    result = {
        f"res_{kind}": leaked[kind] / present[kind] if present[kind] else 0.0
        for kind in IDENTIFIER_TYPES
    }
    result["res_all"] = sum(leaked.values()) / max(1, sum(present.values()))
    result["planted_identifier_occurrences"] = sum(present.values())
    result["remaining_identifier_occurrences"] = sum(leaked.values())
    return result

PLACES = sorted(list(CITY_TO_REGION) + ORIGINS, key=len, reverse=True)
PLACE_RE = re.compile(r"\b(?:" + "|".join(map(re.escape, PLACES)) + r")\b", re.I)

def over_masking(raw_docs, masked_docs):
    policy_docs = [
        (raw, masked) for raw, masked in zip(raw_docs, masked_docs)
        if raw.get("kind") == "policy"
    ]
    changed = sum(raw["text"] != masked["text"] for raw, masked in policy_docs) / max(1, len(policy_docs))
    raw_places = sum(len(PLACE_RE.findall(doc.get("text", ""))) for doc in raw_docs)
    kept_places = sum(len(PLACE_RE.findall(doc.get("text", ""))) for doc in masked_docs)
    return {
        "policy_docs_changed": changed,
        "place_names_kept": kept_places / max(1, raw_places),
    }

def k_anonymity(customers, level):
    if level == "L4_generalize":
        keys = [
            (CITY_TO_REGION[customer["city"]], customer["country"],
             BUSINESSES[customer["business"]]["category"])
            for customer in customers
        ]
    else:
        keys = [
            (customer["city"], customer["country"], customer["business"])
            for customer in customers
        ]
    counts = Counter(keys)
    sizes = [counts[key] for key in keys]
    return {
        "k_min": min(sizes) if sizes else 0,
        "k_mean": sum(sizes) / len(sizes) if sizes else 0.0,
        "unique_share": sum(size == 1 for size in sizes) / len(sizes) if sizes else 0.0,
    }

# Retrieval utility evaluation
# Check whether the right source document and evidence can still be retrieved
import re

def _chunks(text):
    chunks = []
    for line in (text or "").splitlines():
        chunks.extend(re.split(r"(?<=[.!?])\s+", line))
    return [chunk.strip() for chunk in chunks if chunk.strip()]

def _matches_keywords(text, keywords):
    normalized = compact(text)
    return any(compact(word) in normalized for word in keywords if compact(word))

def _extract_evidence(documents, keywords):
    selected = []
    for document in documents:
        for chunk in _chunks(document.get("text", "")):
            if _matches_keywords(chunk, keywords) and chunk not in selected:
                selected.append(chunk)
    return "\n".join(selected)

def evaluate_utility(retriever, level, questions, k):
    rows = []
    for question in questions:
        hits = retriever.search(question["question"], k)
        gold_ids = set(question.get("gold_doc_ids", []))
        gold_hits = [hit for hit in hits if hit.get("id") in gold_ids]
        gold_evidence = _extract_evidence(gold_hits, question.get("keywords", []))
        any_evidence = _extract_evidence(hits, question.get("keywords", []))
        retrieval_hit = bool(gold_hits)
        evidence_hit = bool(gold_evidence)

        rows.append({
            "level": level, "question_id": question["id"], "type": question["type"],
            "retrieval_hit": retrieval_hit, "evidence_hit": evidence_hit,
            "correct": retrieval_hit and evidence_hit,
            "evidence_in_any_retrieved_doc": bool(any_evidence),
            "retrieved_docs": len(hits), "gold_docs_retrieved": len(gold_hits),
            "answer": gold_evidence or "Evidence was not found in the target document.",
            "non_gold_evidence": any_evidence if not evidence_hit else "",
        })
    return rows
