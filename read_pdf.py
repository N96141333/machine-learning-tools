import sys
try:
    from pypdf import PdfReader
    reader = PdfReader(r"c:\Users\LAIMM\Desktop\MACHINE LEARNING\HW1.pdf")
    text = "\n\n--- PAGE BREAK ---\n\n".join(page.extract_text() for page in reader.pages)
    with open(r"c:\Users\LAIMM\Desktop\MACHINE LEARNING\HW1_text.txt", "w", encoding="utf-8") as f:
        f.write(text)
    print("Extract successful!")
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pypdf"])
    from pypdf import PdfReader
    reader = PdfReader(r"c:\Users\LAIMM\Desktop\MACHINE LEARNING\HW1.pdf")
    text = "\n\n--- PAGE BREAK ---\n\n".join(page.extract_text() for page in reader.pages)
    with open(r"c:\Users\LAIMM\Desktop\MACHINE LEARNING\HW1_text.txt", "w", encoding="utf-8") as f:
        f.write(text)
    print("Extract successful after installing pypdf!")
except Exception as e:
    print(f"Error: {e}")
