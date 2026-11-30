import os
from xhtml2pdf import pisa

HTML_FILE = os.path.join(os.path.dirname(__file__), "..", "PROJECT_REPORT.html")
PDF_FILE = os.path.join(os.path.dirname(__file__), "..", "PROJECT_REPORT.pdf")

def convert_html_to_pdf(source_html, output_filename):
    with open(source_html, "r", encoding="utf-8") as f:
        html_content = f.read()
    
    with open(output_filename, "wb") as output_pdf:
        pisa_status = pisa.CreatePDF(html_content, dest=output_pdf)
    
    return pisa_status.err

if __name__ == "__main__":
    print(f"Generating PDF from {HTML_FILE}...")
    err = convert_html_to_pdf(HTML_FILE, PDF_FILE)
    if not err and os.path.exists(PDF_FILE):
        size_kb = os.path.getsize(PDF_FILE) / 1024
        print(f"SUCCESS: Created {PDF_FILE} ({size_kb:.1f} KB)")
    else:
        print(f"FAILED: PDF generation failed with code {err}")
