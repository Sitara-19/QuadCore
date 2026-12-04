from app.safety import DrugItem, check_safety, normalize


def kinds(alerts):
    return {(a["type"], a["severity"]) for a in alerts}


def test_normalize_brand_and_noise():
    assert normalize("Tab. Ecosprin 75mg") == "aspirin"
    assert normalize("DOLO 650") == "paracetamol"


def test_warfarin_aspirin_is_severe_and_deduplicated():
    alerts = check_safety([DrugItem("Warfarin")], [DrugItem("Ecosprin")])
    assert len(alerts) == 1
    assert alerts[0]["severity"] == "severe" and alerts[0]["type"] == "DDI"


def test_nitrate_pde5_contraindicated():
    alerts = check_safety([DrugItem("Sildenafil")], [DrugItem("Isosorbide")])
    assert ("DDI", "contraindicated") in kinds(alerts)


def test_allergy_direct_and_cross_reactivity():
    assert ("ALLERGY", "contraindicated") in kinds(check_safety([DrugItem("Amoxicillin")], [], ["penicillin"]))
    assert ("ALLERGY", "moderate") in kinds(check_safety([DrugItem("Cefixime")], [], ["penicillin"]))


def test_same_class_duplicate():
    alerts = check_safety([DrugItem("Ibuprofen")], [DrugItem("Diclofenac")])
    assert ("DUPLICATE", "moderate") in kinds(alerts)


def test_max_dose():
    alerts = check_safety([DrugItem("Paracetamol", 650, 8)])
    assert ("DOSE", "severe") in kinds(alerts)


def test_safe_combination_has_no_alerts():
    assert check_safety([DrugItem("Metformin")], [DrugItem("Atorvastatin")]) == []


def test_worst_severity_first():
    alerts = check_safety([DrugItem("Warfarin"), DrugItem("Amoxicillin")], [DrugItem("Aspirin")], ["penicillin"])
    assert alerts[0]["severity"] == "contraindicated"
