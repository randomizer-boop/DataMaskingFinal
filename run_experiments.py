# Run masking, attacks and utility experiments
import argparse
import json
import time
import pandas as pd
import config
import generate_corpus
from attacks import attack_attributes, attack_identity
from masking import Masker, generalize
from evaluation import k_anonymity, over_masking, residual_pii, evaluate_utility
from rag import Retriever

def load(name):
    with open(config.DATA_DIR / f"{name}.json", encoding="utf-8") as file:
        return json.load(file)

def save_masked(level, documents):
    config.MASKED_DIR.mkdir(parents=True, exist_ok=True)
    with open(config.MASKED_DIR / f"{level}.json", "w", encoding="utf-8") as file:
        json.dump(documents, file, ensure_ascii=False, indent=2)
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--levels", nargs="+", default=config.LEVELS, choices=config.LEVELS)
    parser.add_argument("--targets", type=int, default=config.N_ATTACK_TARGETS)
    parser.add_argument("--utility", type=int, default=config.N_UTILITY_SHIPMENTS)
    parser.add_argument("--top-k", type=int, default=config.TOP_K)
    parser.add_argument("--mask-only", action="store_true")
    parser.add_argument("--regen", action="store_true")
    args = parser.parse_args()

    if args.regen or not (config.DATA_DIR / "documents.json").exists():
        generate_corpus.main()

    customers = load("customers")
    documents = load("documents")
    questions = load("questions")
    targets = load("targets")[:max(0, args.targets)]
    questions = (
        [item for item in questions if item["type"] == "policy"] +
        [item for item in questions if item["type"] == "shipment"][:max(0, args.utility)]
    )
    customers_by_id = {item["id"]: item for item in customers}

    config.RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    masker = Masker(customers)
    masked_by_level = {}
    masking_rows = []

    print("\n[1/3] MASKING AND PRIVACY METRICS")
    for level in args.levels:
        started = time.perf_counter()
        masked = masker.mask_corpus(documents, level)
        masked_by_level[level] = masked
        save_masked(level, masked)
        row = {
            "level": level,
            "mask_seconds": round(time.perf_counter() - started, 3),
            **residual_pii(documents, masked, customers_by_id),
            **over_masking(documents, masked),
            **k_anonymity(customers, level),
        }
        masking_rows.append(row)
        print(f"  {config.LEVEL_TITLES[level]}: {row['mask_seconds']:.2f}s")

    masking_df = pd.DataFrame(masking_rows)
    masking_df.to_csv(config.RESULTS_DIR / "masking_metrics.csv", index=False)
    print(masking_df.round(3).to_string(index=False))
    if args.mask_only:
        print(f"\nMasking results saved to {config.RESULTS_DIR}")
        return

    print("\n[2/3] IDENTITY ATTACKS, ATTRIBUTE ATTACKS AND UTILITY")
    identity_rows = []
    attribute_rows = []
    utility_rows = []
    generalized_rows = []

    for level in args.levels:
        started = time.perf_counter()
        retriever = Retriever(masked_by_level[level])
        identity_rows.extend(
            attack_identity(retriever, level, customers_by_id, targets, args.top_k)
        )
        attribute_rows.extend(
            attack_attributes(retriever, level, customers_by_id, targets, args.top_k)
        )
        utility_rows.extend(
            evaluate_utility(retriever, level, questions, args.top_k)
        )

        if level == "L4_generalize":
            generalized_questions = [
                {**question, "question": generalize(question["question"])}
                for question in questions if question["type"] == "shipment"
            ]
            generalized_rows.extend(
                evaluate_utility(retriever, level, generalized_questions, args.top_k)
            )
        print(f"  {level}: completed in {time.perf_counter() - started:.2f}s")

    identity_df = pd.DataFrame(identity_rows)
    attribute_df = pd.DataFrame(attribute_rows)
    utility_df = pd.DataFrame(utility_rows)
    identity_df.to_csv(config.RESULTS_DIR / "attack_identity.csv", index=False)
    attribute_df.to_csv(config.RESULTS_DIR / "attack_attributes.csv", index=False)
    utility_df.to_csv(config.RESULTS_DIR / "utility.csv", index=False)

    summary = masking_df.set_index("level")
    if not identity_df.empty:
        cols = [
            "full_name", "surname", "first_name", "name_candidate_found",
            "phone", "email", "identity_success", "any", "target_doc_retrieved"
        ]
        summary = summary.join(identity_df.groupby("level")[cols].mean().add_prefix("A_"))
    if not attribute_df.empty:
        cols = [
            "exact_share", "bucket_share", "precision", "wrong_values",
            "ambiguous_values", "target_doc_retrieved"
        ]
        summary = summary.join(attribute_df.groupby("level")[cols].mean().add_prefix("B_"))
    if not utility_df.empty:
        policy = utility_df[utility_df.type == "policy"].groupby("level")[
            ["correct", "retrieval_hit", "evidence_hit"]
        ].mean().add_prefix("U_policy_")
        shipment = utility_df[utility_df.type == "shipment"].groupby("level")[
            ["correct", "retrieval_hit", "evidence_hit"]
        ].mean().add_prefix("U_shipment_")
        summary = summary.join(policy).join(shipment)

    if generalized_rows:
        generalized_df = pd.DataFrame(generalized_rows)
        generalized_df.to_csv(
            config.RESULTS_DIR / "utility_generalised_queries.csv", index=False
        )
        generalized_summary = generalized_df.groupby("level")[["correct", "retrieval_hit"]].mean()
        summary.loc["L4_generalize", "U_shipment_generalized_correct"] = (
            generalized_summary.loc["L4_generalize", "correct"]
        )
        summary.loc["L4_generalize", "U_shipment_generalized_retrieval_hit"] = (
            generalized_summary.loc["L4_generalize", "retrieval_hit"]
        )

    summary = summary.reindex(args.levels)
    summary.to_csv(config.RESULTS_DIR / "summary.csv")
    print("\n[3/3] SUMMARY (rates are between 0 and 1)")
    print(summary.round(3).T.to_string())
    print(f"\nResults saved to {config.RESULTS_DIR}")
    print("Next: python plot_results.py")

if __name__ == "__main__":
    main()
