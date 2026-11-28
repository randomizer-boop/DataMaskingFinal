# Project settings
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
MASKED_DIR = DATA_DIR / "masked"
RESULTS_DIR = ROOT / "results"
FIG_DIR = RESULTS_DIR / "figures"

#Synthetic data settings
SEED = 42
N_CUSTOMERS = 60
N_ATTACK_TARGETS = 20
N_UTILITY_SHIPMENTS = 20
TOP_K = 5

LEVELS = ["L0_none", "L1_regex", "L2_entity", "L3_pseudo", "L4_generalize"]
LEVEL_TITLES = {
    "L0_none": "L0: no masking",
    "L1_regex": "L1: regex masking",
    "L2_entity": "L2: entity dictionary masking",
    "L3_pseudo": "L3: pseudonymization",
    "L4_generalize": "L4: generalization",
}
