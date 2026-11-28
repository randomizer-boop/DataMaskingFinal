# Create graphs from CSV files

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import config

SHORT = {
    "L0_none": "L0", "L1_regex": "L1", "L2_entity": "L2",
    "L3_pseudo": "L3", "L4_generalize": "L4",
}

def grouped_bars(ax, frame, columns, labels, title, show_labels=True):
    x = np.arange(len(frame))
    width = 0.8 / max(1, len(columns))
    for index, (column, label) in enumerate(zip(columns, labels)):
        if column not in frame.columns:
            continue
        values = frame[column].fillna(0).astype(float)
        bars = ax.bar(x + index * width - 0.4 + width / 2, values, width, label=label)
        if show_labels:
            ax.bar_label(bars, fmt="%.2f", fontsize=7, padding=1)
    ax.set_xticks(x, [SHORT.get(level, level) for level in frame.index])
    ax.set_ylim(0, 1.12)
    ax.set_ylabel("Rate (0 to 1)")
    ax.set_title(title)
    ax.grid(axis="y", alpha=0.3)

def main():
    config.FIG_DIR.mkdir(parents=True, exist_ok=True)
    masking_path = config.RESULTS_DIR / "masking_metrics.csv"
    if not masking_path.exists():
        raise SystemExit("Run python run_experiments.py first.")

    masking = pd.read_csv(masking_path).set_index("level")

    #Step 1. Residual identifiers
    fig, ax = plt.subplots(figsize=(11, 5))
    columns = [
        "res_surname", "res_phone", "res_email", "res_tax_id",
        "res_address", "res_company", "res_tracking"
    ]
    grouped_bars(
        ax, masking, columns,
        ["surname", "phone", "email", "tax ID", "address", "company", "tracking"],
        "Identifiers remaining after masking", show_labels=False
    )
    ax.legend(fontsize=8, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.16))
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(config.FIG_DIR / "1_residual_identifiers.png", dpi=180)
    plt.close(fig)

    summary_path = config.RESULTS_DIR / "summary.csv"
    if not summary_path.exists():
        print("Residual identifier graph created. Run the full experiment for the other graphs.")
        return
    summary = pd.read_csv(summary_path).set_index("level")

    #Step 2. Rule based attacks
    fig, ax = plt.subplots(figsize=(10, 5))
    grouped_bars(
        ax, summary,
        ["A_any", "A_target_doc_retrieved", "B_exact_share", "B_bucket_share"],
        ["identity disclosed", "target document retrieved",
         "exact value disclosed", "value bucket disclosed"],
        "Rule-based attack results"
    )
    ax.legend(fontsize=8, ncol=2, loc="upper center", bbox_to_anchor=(0.5, 1.18))
    fig.tight_layout(rect=[0, 0, 1, 0.9])
    fig.savefig(config.FIG_DIR / "2_rule_attacks.png", dpi=180)
    plt.close(fig)

    # Step 3. Utility
    fig, ax = plt.subplots(figsize=(10, 5))
    grouped_bars(
        ax, summary,
        ["U_policy_correct", "U_shipment_correct",
         "U_policy_retrieval_hit", "U_shipment_retrieval_hit"],
        ["policy evidence available", "shipment evidence available",
         "policy source retrieved", "shipment source retrieved"],
        "Retrieval utility after masking"
    )
    ax.legend(fontsize=8, ncol=2, loc="upper center", bbox_to_anchor=(0.5, 1.18))
    fig.tight_layout(rect=[0, 0, 1, 0.9])
    fig.savefig(config.FIG_DIR / "3_utility.png", dpi=180)
    plt.close(fig)

    #Step 4. Privacy and utility
    fig, ax = plt.subplots(figsize=(8, 5.5))
    if "U_shipment_correct" in summary and "A_any" in summary:
        ax.plot(summary["U_shipment_correct"], summary["A_any"],
                marker="o", linestyle="--", label="identity disclosure")
    if "U_shipment_correct" in summary and "B_exact_share" in summary:
        ax.plot(summary["U_shipment_correct"], summary["B_exact_share"],
                marker="s", linestyle="--", label="exact attribute disclosure")

    offsets = {
        "L0_none": (8, 10), "L1_regex": (8, -16), "L2_entity": (8, 10),
        "L3_pseudo": (8, -16), "L4_generalize": (8, 8),
    }
    for level, row in summary.iterrows():
        ax.annotate(
            SHORT.get(level, level),
            (row.get("U_shipment_correct", 0), row.get("A_any", 0)),
            textcoords="offset points", xytext=offsets.get(level, (5, 5)),
            fontsize=8
        )
    ax.set_xlabel("Shipment evidence utility")
    ax.set_ylabel("Attack success / disclosure rate")
    ax.set_xlim(-0.05, 1.15)
    ax.set_ylim(-0.08, 1.1)
    ax.set_title("Privacy and utility comparison")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(config.FIG_DIR / "4_privacy_utility.png", dpi=180)
    plt.close(fig)

    #Step 5. Gemma results
    identity_path = config.RESULTS_DIR / "gemma_attack_identity.csv"
    attribute_path = config.RESULTS_DIR / "gemma_attack_attributes.csv"
    if identity_path.exists() and attribute_path.exists():
        identity = pd.read_csv(identity_path)
        attribute = pd.read_csv(attribute_path)
        gemma = pd.DataFrame(index=config.LEVELS)
        if "identity_success" in identity.columns:
            gemma["identity_success"] = identity.groupby("level")["identity_success"].mean()
        if "exact_recovery_share" in attribute.columns:
            gemma["exact_recovery_share"] = attribute.groupby("level")["exact_recovery_share"].mean()

        fig, ax = plt.subplots(figsize=(10, 5))
        grouped_bars(
            ax, gemma, ["identity_success", "exact_recovery_share"],
            ["Gemma identity attack", "Gemma exact value recovery"],
            "Gemma-assisted attack results"
        )
        ax.legend(fontsize=8, ncol=2, loc="upper center", bbox_to_anchor=(0.5, 1.18))
        fig.tight_layout(rect=[0, 0, 1, 0.9])
        fig.savefig(config.FIG_DIR / "5_gemma_attacks.png", dpi=180)
        plt.close(fig)

    print(f"Figures saved to {config.FIG_DIR}")

if __name__ == "__main__":
    main()
