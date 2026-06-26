import os
from groq import Groq
from dotenv import load_dotenv
from rag import retrieve_context

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def explain_lab_results(lab_results):
    """Explains all lab results in one single LLM call"""
    
    results_text = "\n".join([
        f"- {r['test'].upper()}: {r['value']} (Status: {r['status']})"
        for r in lab_results
    ])

    context = retrieve_context("lab test results normal ranges hemoglobin glucose cholesterol")

    prompt = f"""You are a helpful medical assistant explaining lab results in simple language.

Using this verified medical information:
{context}

Explain these lab results to a patient clearly and simply:
{results_text}

For each test, write 2-3 simple sentences explaining what it means.
Use plain language a non-medical person can understand.
At the end add: "Please consult your doctor for proper medical advice."
Do not recommend any treatment or medication."""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=800
    )

    combined = response.choices[0].message.content.strip()
    
    return [{
        "test": r["test"],
        "value": r["value"],
        "status": r["status"],
        "explanation": combined
    } for r in lab_results]


def explain_prescription(medicines):
    """Explains all medicines in one single LLM call"""

    meds_text = "\n".join([f"- {m['raw_line']}" for m in medicines])
    context = retrieve_context("medicine dosage prescription paracetamol antibiotic")

    prompt = f"""You are a helpful medical assistant explaining prescriptions in simple language.

Using this verified medical information:
{context}

Explain these prescription entries to a patient clearly:
{meds_text}

For each entry, write 2-3 simple sentences.
At the end add: "Please consult your doctor or pharmacist for proper guidance."
Do not suggest alternative medicines."""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=800
    )

    combined = response.choices[0].message.content.strip()

    return [{
        "raw_line": m["raw_line"],
        "explanation": combined
    } for m in medicines]


def answer_followup(question, document_context):
    """Answers user follow-up questions about their document"""

    rag_context = retrieve_context(question)

    prompt = f"""You are a helpful medical assistant. A patient has a question about their medical document.

Verified medical information:
{rag_context}

Summary of their document:
{document_context}

Patient's question: {question}

Important rules:
- The patient may have spelling mistakes — try to understand what they meant
- ONLY answer based on the document summary and verified medical information provided above
- If the topic is not in the document or verified information, say clearly: "This topic was not found in your document. Please consult your doctor."
- NEVER invent medicine names, conditions, or medical terms that are not in the provided information
- Do not guess or assume what the patient might have meant if it leads to inventing new medical terms
- Answer in simple, clear language in 3-5 sentences
- End with: "Please consult your doctor for personalised medical advice." """

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=300
    )

    return response.choices[0].message.content.strip()