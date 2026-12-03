"""
Local drug-safety knowledge base (offline-friendly, works with no internet).

IMPORTANT: this is a small DEMO dataset for the hackathon. Before any real use it must be
replaced / validated against a licensed source (DrugBank, OpenFDA labels, CDSCO) and
reviewed by a clinician.
"""

# Fallback brand -> generic map (Part 2 does the main mapping; this is a safety net).
BRAND_TO_GENERIC = {
    "ecosprin": "aspirin", "disprin": "aspirin", "aspirin": "aspirin",
    "dolo": "paracetamol", "crocin": "paracetamol", "calpol": "paracetamol",
    "acetaminophen": "paracetamol", "paracetamol": "paracetamol",
    "brufen": "ibuprofen", "combiflam": "ibuprofen", "ibuprofen": "ibuprofen",
    "voveran": "diclofenac", "diclofenac": "diclofenac",
    "glycomet": "metformin", "metformin": "metformin",
    "coumadin": "warfarin", "warfarin": "warfarin",
    "plavix": "clopidogrel", "clopidogrel": "clopidogrel",
    "augmentin": "amoxicillin", "mox": "amoxicillin", "amoxicillin": "amoxicillin",
    "cipro": "ciprofloxacin", "ciplox": "ciprofloxacin", "ciprofloxacin": "ciprofloxacin",
    "atorva": "atorvastatin", "lipitor": "atorvastatin", "atorvastatin": "atorvastatin",
    "zocor": "simvastatin", "simvastatin": "simvastatin",
    "envas": "enalapril", "enalapril": "enalapril",
    "listril": "lisinopril", "lisinopril": "lisinopril",
    "losar": "losartan", "losartan": "losartan",
    "aldactone": "spironolactone", "spironolactone": "spironolactone",
    "sorbitrate": "isosorbide", "isosorbide": "isosorbide",
    "viagra": "sildenafil", "sildenafil": "sildenafil",
    "prozac": "fluoxetine", "fluoxetine": "fluoxetine",
    "ultram": "tramadol", "tramadol": "tramadol",
    "omez": "omeprazole", "omeprazole": "omeprazole",
    "pan": "pantoprazole", "pantoprazole": "pantoprazole",
    "methotrexate": "methotrexate",
    "cefixime": "cefixime", "taxim": "cefixime",
}

# generic -> drug classes / tags
DRUG_CLASSES = {
    "aspirin": ["nsaid", "antiplatelet"],
    "ibuprofen": ["nsaid"],
    "diclofenac": ["nsaid"],
    "warfarin": ["anticoagulant"],
    "clopidogrel": ["antiplatelet"],
    "amoxicillin": ["penicillin"],
    "cefixime": ["cephalosporin"],
    "ciprofloxacin": ["fluoroquinolone"],
    "atorvastatin": ["statin"],
    "simvastatin": ["statin"],
    "enalapril": ["ace_inhibitor"],
    "lisinopril": ["ace_inhibitor"],
    "losartan": ["arb"],
    "spironolactone": ["potassium_sparing"],
    "isosorbide": ["nitrate"],
    "sildenafil": ["pde5"],
    "fluoxetine": ["ssri"],
    "tramadol": ["opioid"],
    "omeprazole": ["ppi"],
    "pantoprazole": ["ppi"],
    "metformin": ["biguanide"],
    "methotrexate": ["antimetabolite"],
    "paracetamol": [],
}

# Same-class duplication worth flagging (two drugs of these classes taken together).
DUPLICATE_CLASSES = {"nsaid", "ssri", "statin", "ace_inhibitor", "arb", "ppi", "opioid"}

# (token_a, token_b, severity, message, recommendation) - tokens are generic names OR class names.
INTERACTION_RULES = [
    ("warfarin", "aspirin", "severe",
     "Warfarin + Aspirin: greatly increased risk of serious bleeding.",
     "Avoid combination unless clearly indicated; monitor INR and bleeding."),
    ("anticoagulant", "nsaid", "severe",
     "Anticoagulant + NSAID: increased risk of GI and other major bleeding.",
     "Prefer paracetamol for pain; if unavoidable, add gastro-protection and monitor."),
    ("nitrate", "pde5", "contraindicated",
     "Nitrate + PDE5 inhibitor (e.g. sildenafil): can cause life-threatening low blood pressure.",
     "Do not co-prescribe."),
    ("ssri", "tramadol", "severe",
     "SSRI + Tramadol: risk of serotonin syndrome and seizures.",
     "Consider an alternative analgesic."),
    ("ace_inhibitor", "potassium_sparing", "severe",
     "ACE inhibitor + potassium-sparing diuretic: risk of dangerously high potassium.",
     "Monitor potassium and kidney function closely."),
    ("ace_inhibitor", "arb", "moderate",
     "ACE inhibitor + ARB: dual blockade raises risk of kidney injury and high potassium.",
     "Generally avoid dual therapy."),
    ("simvastatin", "ciprofloxacin", "minor",
     "Possible mild increase in statin levels.", "Monitor for muscle pain."),
    ("methotrexate", "nsaid", "severe",
     "Methotrexate + NSAID: NSAIDs can raise methotrexate levels to toxic range.",
     "Avoid or monitor blood counts and kidney function."),
    ("warfarin", "ciprofloxacin", "moderate",
     "Warfarin + Ciprofloxacin: can raise INR and bleeding risk.",
     "Monitor INR closely."),
    ("clopidogrel", "omeprazole", "moderate",
     "Omeprazole may reduce the effect of clopidogrel.",
     "Consider pantoprazole instead."),
    ("antiplatelet", "anticoagulant", "severe",
     "Antiplatelet + Anticoagulant: increased bleeding risk.",
     "Confirm this combination is intended; monitor for bleeding."),
]

# Allergy keyword -> related classes that need a caution (cross-reactivity).
ALLERGY_CROSS = {
    "penicillin": ["cephalosporin"],
}

# Demo maximum total daily dose in mg (adult). Clinician must validate.
MAX_DAILY_MG = {
    "paracetamol": 4000,
    "ibuprofen": 3200,
    "diclofenac": 150,
    "metformin": 2550,
    "amoxicillin": 3000,
    "aspirin": 4000,
    "atorvastatin": 80,
}
