import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def extract_lab_data(text):
    """
    LLM-based lab data extractor.
    Asks the LLM to extract structured lab results directly from text.
    """
    prompt = f"""You are a medical data extraction assistant.

Read the following text from a lab report and extract all lab test results.

For each test found, extract:
- test: the name of the test (lowercase, e.g. "hemoglobin", "glucose")
- value: the numeric value as a float
- unit: the unit of measurement (e.g. "g/dL", "mg/dL")
- status: "normal" or "abnormal" based on the reference range in the text, or your medical knowledge if no range is given

Return ONLY a valid JSON array. No explanation, no markdown, no extra text. Just the JSON array.

Example format:
[
  {{"test": "hemoglobin", "value": 14.5, "unit": "g/dL", "status": "normal"}},
  {{"test": "glucose", "value": 141.0, "unit": "mg/dL", "status": "abnormal"}}
]

If no lab results are found, return an empty array: []

Lab report text:
{text[:3000]}"""

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1000,
            temperature=0
        )

        raw = response.choices[0].message.content.strip()

        # Clean up markdown if present
        raw = raw.replace("```json", "").replace("```", "").strip()

        data = json.loads(raw)

        if not isinstance(data, list):
            return None

        # Validate and clean each result
        results = []
        for item in data:
            if not all(k in item for k in ["test", "value", "status"]):
                continue
            try:
                results.append({
                    "test": str(item["test"]).lower().strip(),
                    "value": float(item["value"]),
                    "unit": str(item.get("unit", "")),
                    "status": str(item["status"]).lower().strip(),
                    "raw_line": str(item.get("raw_line", ""))
                })
            except (ValueError, TypeError):
                continue

        return results if results else None

    except json.JSONDecodeError:
        return None
    except Exception:
        return None


def extract_prescription_data(text):
    """
    LLM-based prescription extractor.
    Asks the LLM to extract structured medicine information directly from text.
    """
    prompt = f"""You are a medical data extraction assistant.

Read the following text from a prescription and extract all medicine entries.

For each medicine found, extract:
- raw_line: the full line or entry as it appears
- medicine: the medicine name
- dosage: the dosage (e.g. "500mg") or "not specified"
- frequency: how often to take it (e.g. "twice daily") or "not specified"

Return ONLY a valid JSON array. No explanation, no markdown, no extra text. Just the JSON array.

Example format:
[
  {{"raw_line": "Paracetamol 500mg twice daily", "medicine": "Paracetamol", "dosage": "500mg", "frequency": "twice daily"}},
  {{"raw_line": "Amoxicillin 250mg three times daily", "medicine": "Amoxicillin", "dosage": "250mg", "frequency": "three times daily"}}
]

If no medicines are found, return an empty array: []

Prescription text:
{text[:3000]}"""

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1000,
            temperature=0
        )

        raw = response.choices[0].message.content.strip()
        raw = raw.replace("```json", "").replace("```", "").strip()

        data = json.loads(raw)

        if not isinstance(data, list):
            return None

        results = []
        for item in data:
            if "raw_line" not in item:
                continue
            results.append({
                "raw_line": str(item.get("raw_line", "")),
                "medicine": str(item.get("medicine", "unknown")),
                "dosage": [str(item.get("dosage", "not specified"))],
                "frequency": [str(item.get("frequency", "not specified"))]
            })

        return results if results else None

    except json.JSONDecodeError:
        return None
    except Exception:
        return None