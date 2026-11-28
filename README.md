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

## 1. Project Structure

- `config.py` — project paths, experiment settings, random seed, masking levels and retrieval parameters.
- `domain.py` — synthetic names, products, destination cities, China departure hubs and demonstration scenario data.
- `generate_corpus.py` — generates synthetic customers, shipment cards, support tickets, policy documents, questions and attack targets.
- `masking.py` — implements the five masking levels L0–L4.
- `rag.py` — implements local TF-IDF document retrieval.
- `attacks.py` — implements deterministic identity and attribute disclosure attacks.
- `evaluation.py` — calculates residual identifiers, data changes, k-anonymity indicators and retrieval utility.
- `run_experiments.py` — runs masking, deterministic attacks and utility evaluation.
- `gemma_client.py` — Python client for the local Ollama API.
- `gemma_attacks.py` — runs optional Gemma-based identity and attribute attacks.
- `check_gemma.py` — checks the local Gemma and Ollama connection.
- `plot_results.py` — generates graphs from experiment CSV files.
- `show_example.py` — displays the same document at all five masking levels.
- `tests/` — unit tests for masking, attack scoring, utility evaluation and response parsing.
- `data/` — synthetic source records and generated masked documents.
- `results/` — CSV experiment results and generated figures.
- `requirements.txt` — Python dependencies.
- `README.md` — project documentation and execution instructions.

## 2. Masking Levels

The experiment compares five data representations:

- **L0 — None:** original document text without masking. This is the control condition.
- **L1 — Regex:** masks phone numbers, e-mail addresses, tax identification numbers and street addresses using regular expressions.
- **L2 — Entity Dictionary:** applies L1 and additionally masks known synthetic customer names, company names and shipment tracking numbers. The dictionary is built from the generated customer database. This is a corpus-specific method, not a general-purpose Named Entity Recognition model.
- **L3 — Pseudonymization:** replaces customer names, company names and tracking numbers with stable pseudonyms. This preserves links between documents without displaying the original identifiers.
- **L4 — Generalization:** applies entity masking and generalizes selected quasi-identifiers. Destination cities are replaced with broader regions, exact dates with month and year, weights and shipment values with ranges, and specific products with broader categories.

## 3. Requirements

- Windows 10 or Windows 11.
- Python 3.11 recommended.
- PyCharm or another Python IDE.
- 16 GB RAM is sufficient for the synthetic corpus and baseline experiment.
- A GPU is not required.
- Ollama and `gemma3:1b` are required only for the optional Gemma experiment.

Python dependencies are listed in `requirements.txt`.

No Natasha, spaCy model or additional language model download is required for entity dictionary masking. The entity dictionary is generated directly from the synthetic customer records.

## 4. Installation

Open the project folder in an IDE and select the Python virtual environment used for the project.

Check the Python version:

```powershell
python --version
```

Upgrade pip and install the required packages:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Check that the main dependencies are available:

```powershell
python -c "import numpy, pandas, sklearn, matplotlib; print('Python dependencies OK')"
```

## 5. Generate the Synthetic Corpus

The English synthetic JSON files are included in the repository.

To regenerate the corpus using the fixed random seed, run:

```powershell
python generate_corpus.py
```

The generator creates 60 synthetic customer profiles and a document collection containing shipment cards, support tickets and fictional policy documents.

The scenario includes departure hubs in China and destinations in Russia and Kazakhstan. Generated source files are saved in `data/`.

**Important:** Running this script replaces the existing generated source files. The included corpus can be used without regenerating it.

Real customer or company information must not be added to the demonstration dataset.

## 6. Run Tests and Baseline Experiments

### 6.1 Unit Tests

Run the unit tests before executing the experiment:

```powershell
python -m unittest discover -s tests -v
```

The tests check selected behaviours of masking, identity and attribute scoring, utility evaluation and JSON response parsing.

### 6.2 Baseline Experiment

Run the baseline experiment:

```powershell
python run_experiments.py --targets 20 --utility 20
```

The script processes all five masking levels, generates masked documents, calculates privacy indicators, runs deterministic identity and attribute attacks, and evaluates document retrieval utility.

The experiment generates the following CSV files:

- `results/masking_metrics.csv`
- `results/attack_identity.csv`
- `results/attack_attributes.csv`
- `results/utility.csv`
- `results/summary.csv`
- `results/utility_generalised_queries.csv`

Masked document copies are saved under `data/masked/`.

### 6.3 Masking-Only Mode

To generate masked data and calculate masking metrics without running the full evaluation, use:

```powershell
python run_experiments.py --mask-only
```

## 7. Run Gemma 3 1B Locally

The Gemma experiment is optional and runs locally through Ollama.

Install Ollama from:

https://ollama.com/download

Download the model:

```powershell
ollama pull gemma3:1b
```

Check that the model is available:

```powershell
ollama list
```

The baseline experiment must be completed before running Gemma because the model-based attacker uses the masked document collections generated by the baseline.

Run the Gemma attacks across all five masking levels:

```powershell
python gemma_attacks.py --levels L0_none L1_regex L2_entity L3_pseudo L4_generalize --targets 5
```

Each target requires two model calls per masking level: one identity attack and one attribute attack. Five targets across five masking levels therefore require 50 model calls.

A smaller test run can be performed first:

```powershell
python gemma_attacks.py --levels L0_none L4_generalize --targets 3
```

The script generates:

- `results/gemma_attack_identity.csv`
- `results/gemma_attack_attributes.csv`

The model runs locally through Ollama. No cloud API key is required.

Gemma results are evaluated separately from the deterministic baseline because the model may omit information, return incorrect values or produce malformed responses.

## 8. Generate Graphs and Display Masking Examples

After the baseline and, optionally, the Gemma experiment have been completed, generate the figures:

```powershell
python plot_results.py
```

Generated figures are saved in:

`results/figures/`

Four baseline graphs are generated from the standard experiment results. An additional Gemma graph is generated when both Gemma result CSV files are available.

To display the same document at all five masking levels:

```powershell
python show_example.py
```

To list available document IDs:

```powershell
python show_example.py --list
```

## 9. Attack and Evaluation Methods

### 9.1 Identity Disclosure

The identity attacker receives a public profile containing the target's city, country and business description.

These public attributes are used to retrieve relevant documents. The deterministic attacker then checks whether the target's name, phone number or e-mail address appears in the retrieved context.

The target's private ground-truth information is used only after extraction to evaluate whether the attack successfully identified the customer. It is not provided as input to the attacker.

### 9.2 Attribute Disclosure

The attribute attacker receives a public profile containing the target's name, city, country and business description.

It retrieves relevant documents and attempts to extract the declared shipment values in USD.

The evaluation distinguishes between exact value recovery and bucket disclosure. Exact recovery measures whether the precise shipment value was found. Bucket disclosure measures whether a generalized value range associated with the target was found.

### 9.3 Gemma-Assisted Attacks

Gemma 3 1B receives the public profile and retrieved masked documents. It is instructed to extract candidate names, contact details or declared shipment values and return them in JSON format.

The Python scoring code compares the model's predictions with the synthetic ground truth after inference. The ground-truth answers are not provided to the model.

Gemma is an additional attacker implementation, not a masking component. Its results are reported separately from the deterministic baseline.

### 9.4 Utility Evaluation

The utility evaluation checks whether a question retrieves its designated source document and whether the expected evidence is present in that document.

A question is counted as correct only when both conditions are satisfied.

This is a document retrieval and evidence-availability measure. It does not evaluate the quality of an answer generated by a language model.

The generalized L4 questions are evaluated separately because their wording and information granularity differ from the original shipment questions.

## 10. Important Limitations

1. **Synthetic data:** The dataset is fictional. The results do not estimate the privacy risk of real ChinaShipments Logistics records.
2. **Entity dictionary:** The entity recognizer uses names and company names from the generated customer database. It is not a general-purpose NER model and may not recognize unknown entities.
3. **Retrieval method:** TF-IDF character n-gram retrieval is a lightweight local baseline, not a neural embedding model or a full semantic search system.
4. **Gemma sample size:** The Gemma experiment uses a limited number of targets. Its results may not represent model behaviour across a larger dataset.
5. **Scoring limitations:** Exact-match scoring may miss partial disclosures, alternative number formats or semantically equivalent answers.
6. **Pseudonymization:** Stable pseudonyms preserve links between records. Pseudonymization is not equivalent to full anonymization.
7. **k-anonymity:** The project calculates indicators for selected quasi-identifiers. These indicators do not constitute a formal anonymity guarantee.
8. **Policy documents:** The policy documents are fictional demonstration content and must not be treated as legal advice, customs instructions or confirmed shipping requirements.
9. **Production use:** The project is an educational prototype. It does not implement all controls required for production data protection, such as differential privacy, access control or secure key management.

## 11. Screenshots

Screenshots demonstrating the project setup, execution and experimental results are provided in the `screenshots/` directory.

They illustrate the Python environment, unit tests, baseline experiment, Gemma execution, masking examples and generated results.

## 12. Research Context

The ChinaShipments Logistics case study represents a fictional logistics company transporting goods from Chinese departure hubs to customer destinations in Russia and Kazakhstan.

The experiment demonstrates how different masking techniques affect both privacy protection and the usefulness of logistics documents in an AI-based retrieval scenario.

All generated customer profiles, shipment records, contact information and operational details are synthetic.

---

# Data Dictionary

The project stores its synthetic database as JSON files in the `data/` directory.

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

## Shipment Fields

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

- `card` — shipment card.
- `ticket` — customer support ticket.
- `policy` — fictional demonstration policy.

Each document contains an ID, document type, optional customer ID, optional tracking ID and text.

## questions.json

Contains policy and shipment questions.

- `gold_doc_ids` identifies the expected source document.
- `keywords` contains evidence terms used by the utility evaluation.

## targets.json

Contains customer IDs and public profile fields supplied to the simulated attacker.

The public profiles do not include the target's private contact information. These records are used to evaluate identity and attribute disclosure attacks.