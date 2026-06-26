import os
import warnings
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
warnings.filterwarnings("ignore")

import streamlit as st
import tempfile
from ocr import extract_text
from detector import detect_document_type
from extractor import extract_lab_data, extract_prescription_data
from explainer import explain_lab_results, explain_prescription, answer_followup
from confidence import check_confidence
from pdf_export import generate_pdf_report

st.set_page_config(page_title="Medical Doc Explainer", page_icon="🏥", layout="centered")

st.markdown("""
<style>
/* Background */
.stApp {
    background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    color: white;
}

/* Main container */
.block-container {
    padding-top: 2rem;
    max-width: 800px;
}

/* Title */
h1 {
    background: linear-gradient(90deg, #a78bfa, #60a5fa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 2.5rem !important;
    font-weight: 800 !important;
    text-align: center;
}

/* Subheadings */
h2, h3 {
    color: #a78bfa !important;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: rgba(255,255,255,0.05);
    border: 2px dashed #a78bfa;
    border-radius: 12px;
    padding: 1rem;
}

/* Success box */
[data-testid="stAlert"] {
    border-radius: 10px;
}

/* Expander */
[data-testid="stExpander"] {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(167,139,250,0.3);
    border-radius: 10px;
}

/* Chat input */
[data-testid="stChatInput"] {
    background: rgba(255,255,255,0.05);
    border-radius: 12px;
}

/* Download button */
[data-testid="stDownloadButton"] button {
    background: linear-gradient(90deg, #a78bfa, #60a5fa);
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    padding: 0.5rem 1.5rem;
    width: 100%;
}

/* Divider */
hr {
    border-color: rgba(167,139,250,0.3);
}

/* Metric cards */
[data-testid="stMetric"] {
    background: rgba(255,255,255,0.05);
    border-radius: 10px;
    padding: 1rem;
    border: 1px solid rgba(167,139,250,0.2);
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.05);
    border-radius: 10px;
    border: 1px solid rgba(167,139,250,0.15);
}

/* Spinner */
.stSpinner {
    color: #a78bfa;
}
</style>
""", unsafe_allow_html=True)

st.title("Medical Document Explainer")

st.markdown("""
<p style='text-align:center; color:#94a3b8; font-size:1.1rem; margin-bottom:2rem;'>
Upload a prescription or lab report and get a simple, clear explanation powered by AI.
</p>
""", unsafe_allow_html=True)

st.warning("⚠️ This tool is for informational purposes only. Always consult your doctor for medical advice.")

uploaded_file = st.file_uploader("Upload your document (PDF or image)", type=["pdf", "jpg", "jpeg", "png"])

if uploaded_file is not None:
    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp:
        tmp.write(uploaded_file.read())
        tmp_path = tmp.name

    with st.spinner("Reading document..."):
        text, error = extract_text(tmp_path)

    if error:
        st.error(f"Could not read document: {error}")
    else:
        with st.spinner("Identifying document type..."):
            doc_type = detect_document_type(text)

        if doc_type == "unknown":
            st.error("Could not identify this as a prescription or lab report. Please upload a valid medical document.")
        else:
            st.success(f"Document identified as: **{'Lab Report' if doc_type == 'lab_report' else 'Prescription'}**")

            if doc_type == "lab_report":
                extracted = extract_lab_data(text)
            else:
                extracted = extract_prescription_data(text)

            confidence_result = check_confidence(extracted, doc_type)

            if confidence_result["confidence"] == "low":
                st.error("Low confidence in extraction. Results may be inaccurate.")
            elif confidence_result["confidence"] == "medium":
                st.warning("Medium confidence. Some values may not have been extracted correctly.")

            for w in confidence_result["warnings"]:
                st.caption(f"ℹ️ {w}")

            explanations = None

            if extracted:
                with st.spinner("Generating explanation..."):
                    if doc_type == "lab_report":
                        explanations = explain_lab_results(extracted[:5])
                        st.subheader("📊 Lab Results")
                        for item in extracted[:5]:
                            color = "🔴" if item["status"] == "abnormal" else "🟢"
                            st.write(f"{color} **{item['test'].upper()}** — {item['value']} ({item['status']})")
                        st.subheader("📋 Explanation")
                        st.write(explanations[0]["explanation"])
                    else:
                        explanations = explain_prescription(extracted[:5])
                        st.subheader("💊 Prescription Details")
                        for item in extracted[:5]:
                            st.write(f"💊 {item['raw_line']}")
                        st.subheader("📋 Explanation")
                        st.write(explanations[0]["explanation"])

                # PDF Download button
                st.divider()
                pdf_bytes = generate_pdf_report(doc_type, extracted, explanations, confidence_result)
                st.download_button(
                    label="📥 Download Report as PDF",
                    data=pdf_bytes,
                    file_name="medical_report_explained.pdf",
                    mime="application/pdf"
                )

            else:
                st.warning("Could not extract structured data. Attempting to interpret the document directly...")
                with st.spinner("Interpreting document..."):
                    raw_summary = answer_followup(
                        f"This appears to be a {doc_type.replace('_', ' ')}. Can you explain what it contains and what the patient should know?",
                        text[:1500]
                    )
                st.subheader("Document Interpretation")
                st.write(raw_summary)

            # Store document summary in session for chat
            if "doc_summary" not in st.session_state:
                if doc_type == "lab_report" and extracted:
                    summary_lines = [f"{r['test'].upper()}: {r['value']} ({r['status']})" for r in extracted[:5]]
                    st.session_state.doc_summary = "Lab Report Results:\n" + "\n".join(summary_lines)
                else:
                    st.session_state.doc_summary = text[:1000]

            # Chat section
            st.divider()
            st.subheader("Ask a Question About Your Document")
            st.markdown("<p style='color:#94a3b8;'>Have a question about your results? Ask below.</p>", unsafe_allow_html=True)

            if "chat_history" not in st.session_state:
                st.session_state.chat_history = []

            for msg in st.session_state.chat_history:
                with st.chat_message(msg["role"]):
                    st.write(msg["content"])

            user_question = st.chat_input("e.g. What does high glucose mean? Should I be worried?")

            if user_question:
                st.session_state.chat_history.append({"role": "user", "content": user_question})
                with st.chat_message("user"):
                    st.write(user_question)

                with st.chat_message("assistant"):
                    with st.spinner("Thinking..."):
                        answer = answer_followup(user_question, st.session_state.doc_summary)
                    st.write(answer)
                    st.session_state.chat_history.append({"role": "assistant", "content": answer})

    os.unlink(tmp_path)