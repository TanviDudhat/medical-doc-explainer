# 🏥 Medical Document Explainer

An AI-powered app that reads medical prescriptions and lab reports and explains them in simple, plain language that anyone can understand.

## What it does

- Upload a prescription or lab report as a PDF or image
- Automatically detects whether it is a prescription or lab report
- Extracts key information such as medicines, dosages, and lab values
- Flags abnormal lab results clearly in red
- Explains everything in simple language using RAG over verified medical sources
- Shows a confidence flag when extraction quality is uncertain
- Includes a follow-up chat so users can ask questions about their document

## Tech Stack

| Component | Tool |
|---|---|
| UI | Streamlit |
| OCR | pytesseract + pdfplumber |
| LLM | Groq (llama-3.1-8b-instant) |
| RAG | LangChain + ChromaDB |
| Embeddings | HuggingFace all-MiniLM-L6-v2 |
| Deployment | HuggingFace Spaces |

## Architecture
```
User uploads PDF or image
        ↓
OCR extracts raw text
        ↓
Document type detection — prescription or lab report
        ↓
Structured extraction of medicines and lab values
        ↓
Confidence flagging if extraction is uncertain
        ↓
RAG retrieves relevant context from verified medical sources
        ↓
LLM generates plain language explanation
        ↓
User can ask follow-up questions via chat
```

## How to run locally

**Step 1 — Clone the repository**
```bash
git clone https://github.com/yourusername/medical-doc-explainer.git
cd medical-doc-explainer
```

**Step 2 — Install dependencies**
```bash
pip install -r requirements.txt
```

**Step 3 — Install Tesseract OCR**

Download and install from: https://github.com/UB-Mannheim/tesseract/wiki

**Step 4 — Set up your API key**

Create a `.env` file in the project folder and add:
```
GROQ_API_KEY=your_groq_api_key_here
```

**Step 5 — Run the app**
```bash
streamlit run app.py
```

## Important Disclaimer

This tool is for informational purposes only. It does not provide medical advice, diagnosis, or treatment recommendations. Always consult a qualified doctor for any medical decisions.

## Author

Tanvi Dudhat

Master of Applied Artificial Intelligence(Professional) — Deakin University, Australia