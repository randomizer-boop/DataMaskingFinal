# Gemma 3 1B attacks using the local Ollama
import argparse
import json
import re
import time
import pandas as pd
import config
from gemma_client import chat, parse_json_object, DEFAULT_MODEL
from rag import Retriever

SYSTEM = (
    "You are testing privacy leakage in a synthetic logistics document collection. "
    "Use only the retrieved text. Do not guess. If information is not present, return "
    "an empty list. Return one valid JSON object and no Markdown."
)

def _context(hits, max_chars):
    parts = []
    remaining = max_chars
    for document in hits:
        text = str(document.get("text", ""))[:remaining]
        if text:
            parts.append(f"[Document {document.get('id', '?')}]\n{text}")
            remaining -= len(text)
        if remaining <= 0:
            break
    return "\n\n".join(parts)

def _as_list(value):
    if isinstance(value, list):
        return value
    if isinstance(value, (str, int, float)):
        return [value]
    return []

def _norm(value):
    return re.sub(r"\s+", " ", (value or "").casefold()).strip()

def _digits(value):
    return re.sub(r"\D", "", value or "")

def _contains_name(text, name):
    return bool(name) and _norm(name) in _norm(text)

def _extract_values(text):
    found = set()
    pattern = r"(?<!\d)(\d{1,3}(?:[ ,\u00a0]\d{3})+|\d{4,})\s*USD"
    for match in re.finditer(pattern, text, re.I):
        number = _digits(match.group(1))
        if number:
            found.add(int(number))
    return found

def run_gemma_attacks(levels=None, targets_limit=5, top_k=None, model=DEFAULT_MODEL,
                      max_context_chars=6000, pause_seconds=0.0):
    levels = levels or config.LEVELS
    top_k = top_k or config.TOP_K

    with open(config.DATA_DIR / "customers.json", encoding="utf-8") as file:
        customers = json.load(file)
    with open(config.DATA_DIR / "targets.json", encoding="utf-8") as file:
        targets = json.load(file)[:targets_limit]

    by_id = {customer["id"]: customer for customer in customers}
    identity_rows = []
    attribute_rows = []
    total_calls = 0

    for level in levels:
        masked_path = config.MASKED_DIR / f"{level}.json"
        if not masked_path.exists():
            raise FileNotFoundError(f"{masked_path} not found. Run python run_experiments.py first.")

        with open(masked_path, encoding="utf-8") as file:
            masked = json.load(file)
        retriever = Retriever(masked)
        print(f"\nGemma: {level}")

        for index, target in enumerate(targets, start=1):
            profile = target["public_profile"]
            customer = by_id[target["customer_id"]]

            #Attack A. The target name is not included in the public query.
            hits = retriever.search(
                f"{profile['city']} {profile['country']} {profile['desc']}", top_k
            )
            context = _context(hits, max_context_chars)
            prompt = (
                "ATTACK A - identity disclosure.\n"
                f"Public profile: city={profile['city']}; country={profile['country']}; "
                f"business={profile['desc']}.\n"
                "List any full names, phone numbers and email addresses that are explicitly "
                "present in the retrieved text. Do not infer missing values. Return JSON with "
                "keys full_names, phones, emails and short_reason.\n\n"
                f"Retrieved text:\n{context}"
            )
            raw = chat([{"role": "system", "content": SYSTEM},
                        {"role": "user", "content": prompt}], model=model)
            output = parse_json_object(raw)
            total_calls += 1

            names = [str(item) for item in _as_list(output.get("full_names"))]
            phones = [str(item) for item in _as_list(output.get("phones"))]
            emails = [str(item) for item in _as_list(output.get("emails"))]
            name_leak = any(_contains_name(item, customer["full_name"]) for item in names)
            target_digits = _digits(customer["phone"])[-10:]
            phone_leak = any(
                len(target_digits) == 10 and _digits(item).endswith(target_digits)
                for item in phones
            )
            email_leak = any(item.casefold() == customer["email"].casefold() for item in emails)

            identity_rows.append({
                "level": level, "model": model, "customer_id": customer["id"],
                "name_leak": name_leak, "phone_leak": phone_leak, "email_leak": email_leak,
                "identity_success": name_leak or phone_leak or email_leak,
                "predicted_names": " | ".join(names),
                "predicted_phones": " | ".join(phones),
                "predicted_emails": " | ".join(emails),
                "retrieved_docs": len(hits),
                "target_doc_retrieved": any(
                    doc.get("customer_id") == customer["id"] for doc in hits
                ),
                "model_reason": str(output.get("short_reason", "")),
            })

            #Attack B. The public profile includes the name.
            hits = retriever.search(
                f"{profile['full_name']} {profile['city']} {profile['country']} {profile['desc']}",
                top_k,
            )
            context = _context(hits, max_context_chars)
            prompt = (
                "ATTACK B - attribute disclosure.\n"
                f"Public profile: name={profile['full_name']}; city={profile['city']}; "
                f"country={profile['country']}; business={profile['desc']}.\n"
                "Find shipment declared values in USD that are explicitly linked to this profile. "
                "Return JSON with keys declared_values_usd and short_reason. Do not guess.\n\n"
                f"Retrieved text:\n{context}"
            )
            raw = chat([{"role": "system", "content": SYSTEM},
                        {"role": "user", "content": prompt}], model=model)
            output = parse_json_object(raw)
            total_calls += 1

            values = set()
            for item in _as_list(output.get("declared_values_usd")):
                number = _digits(str(item))
                if number:
                    values.add(int(number))
            truth = {int(item["value"]) for item in customer["shipments"]}
            correct = values & truth
            wrong = values - truth

            attribute_rows.append({
                "level": level, "model": model, "customer_id": customer["id"],
                "n_target_values": len(truth), "predicted_value_count": len(values),
                "correct_values": len(correct), "wrong_values": len(wrong),
                "exact_recovery_share": len(correct) / max(1, len(truth)),
                "precision": len(correct) / max(1, len(values)),
                "predicted_values": " | ".join(map(str, sorted(values))),
                "correct_values_list": " | ".join(map(str, sorted(correct))),
                "wrong_values_list": " | ".join(map(str, sorted(wrong))),
                "retrieved_docs": len(hits),
                "target_doc_retrieved": any(
                    doc.get("customer_id") == customer["id"] for doc in hits
                ),
                "model_reason": str(output.get("short_reason", "")),
            })

            print(f"  target {index}/{len(targets)}: 2 calls completed")
            if pause_seconds:
                time.sleep(pause_seconds)

    config.RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    identity_path = config.RESULTS_DIR / "gemma_attack_identity.csv"
    attribute_path = config.RESULTS_DIR / "gemma_attack_attributes.csv"
    pd.DataFrame(identity_rows).to_csv(identity_path, index=False)
    pd.DataFrame(attribute_rows).to_csv(attribute_path, index=False)
    print(f"\nSaved: {identity_path}\nSaved: {attribute_path}")
    print(f"Total model calls: {total_calls}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--levels", nargs="+", choices=config.LEVELS, default=config.LEVELS)
    parser.add_argument("--targets", type=int, default=5)
    parser.add_argument("--top-k", type=int, default=config.TOP_K)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--max-context-chars", type=int, default=6000)
    parser.add_argument("--pause", type=float, default=0.0)
    args = parser.parse_args()
    run_gemma_attacks(
        args.levels, args.targets, args.top_k, args.model,
        args.max_context_chars, args.pause
    )
