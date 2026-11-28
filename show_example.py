# Print one document at all fivee masking levels
import argparse
import json
import config

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--doc", help="document ID, for example T1012")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()

    corpora = {}
    for level in config.LEVELS:
        path = config.MASKED_DIR / f"{level}.json"
        if not path.exists():
            raise SystemExit("Masked files are missing. Run python run_experiments.py first.")
        with open(path, encoding="utf-8") as file:
            corpora[level] = {item["id"]: item for item in json.load(file)}

    raw = corpora["L0_none"]
    if args.list:
        for kind in ("ticket", "card", "policy"):
            ids = [key for key, item in raw.items() if item["kind"] == kind][:8]
            print(f"{kind}: {', '.join(ids)}")
        return

    doc_id = args.doc or next(
        key for key, item in raw.items() if item["kind"] == "ticket"
    )
    for level in config.LEVELS:
        print("=" * 90)
        print(config.LEVEL_TITLES[level])
        print("-" * 90)
        print(corpora[level][doc_id]["text"])
    print("=" * 90)

if __name__ == "__main__":
    main()
