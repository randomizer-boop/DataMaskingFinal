# ChinaShipments Logistics — Data Masking Demo

**Course:** Introduction to Information Security  
**Track:** Data Masking  
**Format:** Demo Development  
**Case study:** ChinaShipments Logistics, a logistics scenario for shipments from China to Russia and Kazakhstan  
**Data language:** English  
**Optional local model:** Gemma 3 1B through Ollama (`gemma3:1b`)

This project uses the **ChinaShipments Logistics** case study from my bachelor thesis. The case name and business context are kept the same for consistency.
All data shown — including customer records, shipment details, phone numbers, addresses, tax identification numbers, and company names — is synthetic. It is not real business information and should not be regarded as such.

The demo tests five levels of data masking, identified as L0 to L4. It examines whether customer identities or shipment details can be recovered after masking. A standard fixed masking method is included for comparison. The Gemma 3 1B model is available as an optional tool to simulate potential attempts to recover hidden data.

The project also verifies whether original documents and supporting information can still be accurately found after masking is applied. Document retrieval uses a standard word-matching method rather than advanced artificial intelligence. Gemma is used only for testing data recovery, and this demonstration is intended for educational purposes — it is not a professional system designed for real-world data protection.

## 1. Project files

- `generate_corpus.py` — creates 60 synthetic customers, shipment cards, support tickets, policies, questions and attack targets.
- `domain.py` — destination cities in Russia and Kazakhstan, China departure hubs, products, names and demo policy issue types.
- `masking.py` — implements L0-L4.
- `rag.py` — local TF-IDF document retrieval.
- `attacks.py` — deterministic identity and attribute disclosure attacks.
- `metrics.py` — residual identifiers, data changes and simple k-anonymity indicators.
- `utility.py` — checks whether the gold source document and expected evidence are retrieved.
- `run_experiments.py` — runs masking, attacks and utility evaluation.
- `gemma_client.py` — small Python client for the local Ollama API.
- `gemma_attacks.py` — optional Gemma identity and attribute attacks.
- `plot_results.py` — creates graphs from CSV results.
- `show_example.py` — prints the same document at L0-L4.
- `tests/` — small tests for attack scoring, utility and response parsing.
- `data/` — generated synthetic source records; masked copies are saved in `data/masked/`.
- `results/` — CSV files and figures from the experiment.

## 2. Masking levels

- **L0 — None:** original document text.
- **L1 — Regex:** masks phone, e-mail, tax ID and street address patterns.
- **L2 — Entity dictionary:** masks the exact synthetic customer and company names listed in the generated customer database, plus tracking numbers. This is a simple corpus-specific entity recognizer, not a general-purpose NER model.
- **L3 — Pseudonymization:** replaces names, companies and tracking numbers with stable pseudonyms. It keeps links between documents.
- **L4 — Generalization:** applies entity masking and then generalizes destination cities, dates, weights, shipment values and product names.

## 3. Requirements

- Windows 10/11.
- Python 3.11 recommended.
- PyCharm or another Python editor.
- 16 GB RAM is enough for the synthetic corpus and baseline.
- GPU is not required.
- Ollama and `gemma3:1b` are needed only for the optional Gemma stage.

Python packages are listed in `requirements.txt`. No Natasha, spaCy model or other language model download is needed for entity masking. The entity dictionary is built from the synthetic customer records.

## 4. Install packages

Open this folder in PyCharm. Select your Python virtual environment, then run:

```powershell
python --version
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Check the imports:

```powershell
python -c "import numpy, pandas, sklearn, matplotlib; print('Python dependencies OK')"
```

## 5. Generate the English corpus

The English JSON files are included. To recreate them with the fixed seed, run:

```powershell
python generate_corpus.py
```

This creates 60 customers and a synthetic document collection. Destinations are in Russia and Kazakhstan. Departure hubs are in China. The source files are written to `data/`.

Do not replace the synthetic records with real customer data.

## 6. Run tests and baseline experiments

Run the tests:

```powershell
python -m unittest discover -s tests -v
```

Run the full baseline experiment:

```powershell
python run_experiments.py --targets 20 --utility 20
```

This processes all five masking levels. It writes:

- `results/masking_metrics.csv`
- `results/attack_identity.csv`
- `results/attack_attributes.csv`
- `results/utility.csv`
- `results/summary.csv`
- `results/utility_generalised_queries.csv`

Masked document files are saved under `data/masked/`.

For masking and privacy metrics only:

```powershell
python run_experiments.py --mask-only
```

## 7. Run Gemma 3 1B locally

Install Ollama from https://ollama.com/download, then run:

```powershell
ollama pull gemma3:1b
ollama list
```

Run the English Gemma attacks after the baseline has created the masked corpora:

```powershell
python gemma_attacks.py --levels L0_none L1_regex L2_entity L3_pseudo L4_generalize --targets 5
```

Each target uses two model calls per masking level. Five targets across five levels means 50 calls. Start with a smaller run if needed:

```powershell
python gemma_attacks.py --levels L0_none L4_generalize --targets 3
```

The script writes:

- `results/gemma_attack_identity.csv`
- `results/gemma_attack_attributes.csv`

The model runs locally through Ollama. No cloud API key is used.

## 8. Generate graphs and show a masking example

After the baseline and Gemma CSV files are available, run:

```powershell
python plot_results.py
```

Figures are saved to `results/figures/`.

To print one document at all five masking levels:

```powershell
python show_example.py
```

To list document IDs:

```powershell
python show_example.py --list
```

## 9. What the attacks measure

**Identity disclosure:** The attacker uses public city, country and business-description fields to retrieve documents. The deterministic attack checks whether the target's name, phone or e-mail appears in the retrieved context. The target's private ground-truth values are used only after extraction to score the result.

**Attribute disclosure:** The attacker uses a public profile that includes the target's name, city, country and business type. It attempts to recover declared shipment values from retrieved documents. Exact values and generalized value buckets are measured separately.

**Gemma attacks:** Gemma receives the public profile and retrieved masked text. It returns candidate names, contact details or declared values in JSON. The scoring code compares these predictions with synthetic ground truth after inference. Gemma can miss information or hallucinate, so its results are kept separate from the deterministic baseline.

**Utility:** A question is counted as correct only when a designated source document is retrieved and the expected evidence is present in that source. This is a retrieval/evidence measure, not a score for an LLM-generated answer.

## 10. Important limitations

1. The corpus is synthetic. The results do not estimate real-world risk for ChinaShipments Logistics.
2. The entity dictionary recognizes the generated customer and company names. It is not a general English NER model and may not recognize unknown names in arbitrary documents.
3. TF-IDF retrieval is not a neural embedding model.
4. Gemma is tested on a small number of targets. A failed attack does not prove anonymity.
5. Exact-match scoring may miss partial disclosures or alternative number formats.
6. Pseudonymization preserves links between records and is not the same as anonymization.
7. The k-anonymity indicator checks only the selected quasi-identifiers. It is not a formal guarantee.
8. The policy documents are fictional demonstration content, not legal or customs advice.

## 11. Screenshots for the assignment

Capture these screenshots on your computer and place them in a folder named `screenshots/`:

1. PyCharm project tree and selected Python interpreter.
2. Successful dependency check.
3. `ollama list` showing `gemma3:1b`.
4. Unit tests passing.
5. Baseline experiment summary for L0-L4.
6. Gemma experiment command and completion output.
7. `show_example.py` showing the five masking levels.
8. The `results/figures/` folder.
9. `summary.csv` opened in PyCharm or Excel.

## 12. Research note

The project uses the ChinaShipments Logistics case-study name to match the bachelor thesis. The scenario represents goods moving from Chinese departure hubs to customer destinations in Russia and Kazakhstan. All generated customer and shipment information is fictional. If the thesis contains real company details, keep those facts separate from the synthetic records used in this security experiment.


## Source code repository
If this project is published on GitHub, add the repository URL here before submission. The ZIP package should still be submitted through the instructor's required channel.

---

# Data dictionary

The project stores its synthetic database as JSON files in `data/`.

## customers.json

| Field | Meaning |
|---|---|
| `id` | Synthetic customer ID |
| `kind` | `company` or `sole_proprietor` |
| `first`, `surname`, `full_name` | Synthetic customer name |
| `phone`, `email` | Synthetic contact details |
| `tax_id` | Synthetic 12-digit tax identifier |
| `company` | Synthetic company name, if applicable |
| `city`, `country` | Customer destination city and country |
| `address` | Synthetic delivery address |
| `business`, `desc` | Customer business category and description |
| `shipments` | Shipment records associated with the customer |

## Shipment fields

| Field | Meaning |
|---|---|
| `tracking` | Synthetic shipment tracking ID |
| `origin` | Departure hub in China |
| `destination`, `destination_country` | Delivery city and country |
| `mode` | Sea, rail, road or air |
| `cargo` | Product description |
| `weight` | Shipment weight in kilograms |
| `value` | Declared value in USD |
| `date` | Shipment date in YYYY-MM-DD format |
| `issue`, `delay` | Synthetic operational issue and delay |

## documents.json

Contains three document types:
- `card`: shipment card
- `ticket`: customer support ticket
- `policy`: fictional demonstration policy

Each document has an ID, type, optional customer ID, optional tracking ID and text.

## questions.json

Contains policy and shipment questions. `gold_doc_ids` identifies the expected source document. `keywords` contains evidence terms used by the utility evaluation.

## targets.json

Contains the customer ID and the public profile fields supplied to the simulated attacker. The ground-truth contact information is not included in the public profile.

---

# Audit notes

- The corpus and code are now English-language.
- The case-study scenario is ChinaShipments Logistics, with shipments from China to Russia and Kazakhstan.
- All generated customers, contacts, addresses, tax IDs, companies and shipment details are synthetic.
- L2 uses a dictionary of the generated customer and company names. It is not a general-purpose NER model.
- The retriever is character n-gram TF-IDF, not neural embeddings.
- Gemma 3 1B is an optional local attacker through Ollama.
- Old Russian-language experiment CSV files must not be mixed with the new English experiment.
- Run the baseline and Gemma experiments again after using this English project.


## Project module reference

- `config.py`: paths, experiment settings and masking-level names.
- `domain.py`: synthetic logistics categories, locations and value helpers.
- `generate_corpus.py`: creates the synthetic customers, documents, questions and attack profiles.
- `masking.py`: implements masking levels L0-L4.
- `rag.py`: retrieves documents using character n-gram TF-IDF.
- `attacks.py`: deterministic identity and shipment-attribute attacks.
- `evaluation.py`: privacy metrics and retrieval-utility evaluation.
- `run_experiments.py`: runs the baseline experiment and writes CSV results.
- `gemma_client.py` and `gemma_attacks.py`: optional local Gemma integration and attacks.
- `check_gemma.py`: checks the local Ollama/Gemma connection.
- `plot_results.py`: creates figures from the CSV results.
- `show_example.py`: displays one document at all five masking levels.
- `tests/`: unit tests for evaluation and Gemma response handling.

The project is a classroom demonstration using synthetic data. It is not a production anonymization system.
