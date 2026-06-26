from ocr import extract_text
from extractor import extract_lab_data

text, error = extract_text(r"C:\Users\TANVI\Desktop\sample_lab_report.pdf")
if text:
    results = extract_lab_data(text)
    if results:
        for r in results:
            print(r)
    else:
        print("No results extracted")