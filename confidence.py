def check_confidence(extracted_data, doc_type):
    """
    Checks the quality of extracted data and returns confidence flags.
    Returns a dict with overall confidence and any warnings.
    """
    warnings = []
    confidence = "high"

    if extracted_data is None:
        return {
            "confidence": "low",
            "warnings": ["No data could be extracted from this document. The document may be unclear, handwritten, or in an unsupported format."]
        }

    if doc_type == "lab_report":
        if len(extracted_data) < 2:
            confidence = "medium"
            warnings.append("Only a small number of lab values were detected. Some results may have been missed.")

        for item in extracted_data:
            if item["value"] <= 0:
                confidence = "medium"
                warnings.append(f"Suspicious value detected for '{item['test']}': {item['value']}. This may be an extraction error.")

    if doc_type == "prescription":
        if len(extracted_data) < 1:
            confidence = "low"
            warnings.append("No medicine entries could be clearly identified in this prescription.")

        for item in extracted_data:
            if item["dosage"] == ["not specified"] and item["frequency"] == ["not specified"]:
                confidence = "medium"
                warnings.append(f"Could not extract dosage or frequency for: '{item['raw_line']}'. Please verify manually.")

    if not warnings:
        warnings.append("Extraction looks good. Always verify important medical information with your doctor.")

    return {
        "confidence": confidence,
        "warnings": warnings
    }