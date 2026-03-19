import tkinter as tk
from tkinter import filedialog, messagebox
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from PyPDF2 import PdfReader, PdfWriter
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import io
from datetime import datetime

# Sample private key (replace this with your actual RSA private key data in PEM format)
PRIVATE_KEY_DATA = b"""
-----BEGIN PRIVATE KEY-----
MIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQC3V2DUSFv4Pcbg
aS7QCdZwhGT5rTghI4qHl77sFHIyobjVt937FvlLe/JQSYf+RVe7varX6rYYco7v
uLagb83UBcPWTsVRayBGq/UtH1npFVRSIUD4erwsjG0qmtAUE/0CRyI+8rVo9ff0
uu2EpbDEGNRrY6GHlpEOlCWb9Ycq+2F0yyX3thLoHd8ZO0RNH5SE9i5LK0nvXD94
+uSubZeatl0VvzmKFtKlhbh9GLJhKMdzWJ0JTkhH3GVT7Vrb9TLNlBwuly3QQZp4
icVb4NqzARIAkBaLhbIVxT2ocQpKNQcF6t0UggyEsq1WUYpDAvSKeBGuFrGjD1+R
oqmjOiR5AgMBAAECggEAPKrHObdv52bZxixH90MqGDVXDF9LMXwHPPLzlD73wtVM
yjt7Uri5aUbsWbDbNUJQ06jhPW1HMDPIJH7kv5X/b+cwdFvAYz6lgX0pNfMn1z7d
lge27gH+/mbBQNXVgK9Ui0pqhJXffYnWsL6iFcCWC22D7L0dGDa0bTSMdVz7izbu
aFd3d/+js8xgL6FQViLcAllyasCLvW+kFbr3JnCZ/+wdhww7TyHnwR9a1rK21pZG
RV/zkSJhmZnSPcokQgqUP8P1KQVYcEQ+5JNPprIiEMl4UNbeGpCodlLyFnBH42cd
jf9KFg9sxXSG5X5Gx2fMYaWXtrnKyFtJWUGRBcojeQKBgQD8nOiAWJuXuQhg1ygS
9ToXMYfr2Z4ZIm8k1qJGMnnvgEvDBwocPuHNghQbN1c4UFvWDc3S+0bdf8wbHCXm
woAXFv3bhWq3L9cOPifSY08jYPmv8vVCKti6OCJaa1YWxfXXaa55zOEz1kFJF04V
5h13S3v/I4vp+2mwFpt8sOO+XwKBgQC5zLIhmjQBvgQj51lKVDL/nRNmfkQKverw
BqzNBqNa2JdZQjoIaB1aSVkPivYJmOW5F3ZVCETROWWkDrGXIlMncXSM9LH1gn6g
PUjBP7UxRvwnx98S+UGURLklkMwdVUZ4VrICpyiv04S5Sb33zUWVT5UkRK/UTtOi
KIZhoKJcJwKBgHlKMYxmfxajXjV5OSGZIzI9swB4NaPl1629bJ7933Qyiq3ytFUJ
kEunWFYVBUjhtKabbCcQRV9W3D5sDnq1CuGLRYpgjfO1AbIx/9bRng7joh9sLXx+
rB8FkuENRoGavUaX1JFg4QSNrD0W9oQnQCCmWrwPaj+HWqCUykVdfYxLAoGBALjG
sYBpcr8o0cVDFrGs+urqs5iCifiE11jNypw7tclrDVlfW4dww4A+4atrbzQsMonY
o339MzM/+a0mT8cWA8x+MILd9v1KQdPqHqjRSsku5yZIx7h+2pExp0+MqPGjFOoo
je/Ffdkeaig7Bgmiw0iyVIg1JwflPONPmhUNQ2qRAoGAV8uJMU2J/Z4HLhlbrfl1
xAbHbJZt2iwJD5E2jpb8EfgR9hVXDN6qTAaZlZC5UPYSHtLGBGYwu7jH4K+ktB79
GjNS2Vi67QEprnkWk5Wqli7Fbmd8j52uEac8hNUFwYK9DSjtrrbOcRHh1gMbiDUr
pOMbW70lQAAA1PaqFfN3ddw=
-----END PRIVATE KEY-----
"""
USERNAME = "John Doe"

def embed_qr_and_text(input_pdf_path):
    # Load the input PDF
    reader = PdfReader(input_pdf_path)
    writer = PdfWriter()

    # Create a new PDF to overlay QR code and text
    packet = io.BytesIO()
    can = canvas.Canvas(packet, pagesize=letter)
    can.setFont("Helvetica", 10)

    # Add the QR code
    qr_code_img = Image.open("public_key_qr.png")
    qr_code_img = qr_code_img.resize((100, 100))
    qr_code_img_path = "resized_qr_code.png"
    qr_code_img.save(qr_code_img_path)

    can.drawImage(qr_code_img_path, 10, 10, width=100, height=100)  # Adjust position and size

        # Add text without overlapping the QR code
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    can.drawString(120, 50, f"Digitally signed by {USERNAME}")
    can.drawString(120, 35, f"on {timestamp}")

    can.save()
    packet.seek(0)
    overlay_pdf = PdfReader(packet)

    # Merge the overlay onto each page of the input PDF
    for page_num in range(len(reader.pages)):
        page = reader.pages[page_num]
        if page_num == len(reader.pages) - 1:  # Only add to the last page
            overlay_page = overlay_pdf.pages[0]
            page.merge_page(overlay_page)
        writer.add_page(page)

    # Save the modified PDF
    output_pdf_path = "document_with_qr.pdf"
    with open(output_pdf_path, "wb") as output_pdf:
        writer.write(output_pdf)

    return output_pdf_path

def sign_document(file_path, private_key_data):
    try:
        # Load the RSA private key from PEM format
        private_key = serialization.load_pem_private_key(
            private_key_data,
            password=None  # Assuming no password protection
        )

        # Embed QR code and text into the document
        modified_pdf_path = embed_qr_and_text(file_path)

        # Read the modified document data in binary mode
        with open(modified_pdf_path, "rb") as file:
            document_data = file.read()

        # Compute SHA-256 hash of the document
        hash_algorithm = hashes.SHA256()
        hash_value = hashes.Hash(hash_algorithm)
        hash_value.update(document_data)
        digest = hash_value.finalize()

        # Sign the hash digest
        signature = private_key.sign(
            digest,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )

        # Determine the output file path for the signed document
        signed_file_path = modified_pdf_path[:-4] + "_signed.pdf"  # Assuming the input file is a PDF

        # Write the signed document to the output file
        with open(signed_file_path, "wb") as signed_file:
            signed_file.write(document_data)
            signed_file.write(signature)

        messagebox.showinfo("Success", f"Document signed and saved as {signed_file_path}")

    except Exception as e:
        messagebox.showerror("Error", f"Failed to sign document: {e}")

def browse_file_and_sign(private_key_data):
    file_path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")])
    if file_path:
        sign_document(file_path, private_key_data)

# Create the main window
root = tk.Tk()
root.title("Digital Document Signer")

# Create a button for signing documents
sign_button = tk.Button(root, text="Browse Document and Sign", command=lambda: browse_file_and_sign(PRIVATE_KEY_DATA))
sign_button.pack(pady=10)

# Run the main event loop
root.mainloop()
