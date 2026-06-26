def detect_document_type(text):
    text_lower = text.lower()

    prescription_keywords = [
        "prescribed", "prescription", "rx", "tablet", "capsule",
        "syrup", "mg", "dose", "dosage", "twice daily", "once daily",
        "take", "refill", "dispense", "pharmacist", "sig",
        "clinic", "hospital", "doctor", "dr.", "mbbs", "md",
        "patient", "diagnosis", "tab", "cap", "inj", "oint",
        "morning", "night", "daily", "days", "weeks",
        "bp", "fever", "pain", "infection", "hypertension"
    ]

    lab_report_keywords = [
        "lab report", "laboratory", "test report", "blood test",
        "haemoglobin", "hemoglobin", "glucose", "cholesterol",
        "platelet", "wbc", "rbc", "creatinine", "urine", "serum",
        "normal range", "reference range", "result", "specimen",
        "pathology", "diagnostic", "sample", "collected"
    ]

    prescription_score = sum(1 for word in prescription_keywords if word in text_lower)
    lab_score = sum(1 for word in lab_report_keywords if word in text_lower)

    if prescription_score == 0 and lab_score == 0:
        return "unknown"
    elif prescription_score >= lab_score:
        return "prescription"
    else:
        return "lab_report"