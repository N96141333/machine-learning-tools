import sys
import subprocess

def install_and_import(package):
    try:
        __import__(package)
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])

install_and_import('markdown_pdf')

from markdown_pdf import Section, MarkdownPdf

try:
    pdf = MarkdownPdf()
    with open(r'C:\Users\LAIMM\.gemini\antigravity\brain\01b41826-137e-4a3e-8f39-596d8f3f3130\implementation_plan.md', 'r', encoding='utf-8') as f:
        md_content = f.read()
    pdf.add_section(Section(md_content))
    pdf.meta["title"] = "AI Agent Implementation Plan"
    pdf.save("AI_Agent_Implementation_Plan.pdf")
    print("PDF generated successfully.")
except Exception as e:
    print(f"Error generating PDF: {e}")
