import tkinter as tk
from tkinter import filedialog, messagebox
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization
from PyPDF2 import PdfReader
from datetime import datetime

# Sample public key
SAMPLE_PUBLIC_KEY = b"""
-----BEGIN PUBLIC KEY-----
MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAt1dg1Ehb+D3G4Gku0AnW
cIRk+a04ISOKh5e+7BRyMqG41bfd+xb5S3vyUEmH/kVXu72q1+q2GHKO77i2oG/N
1AXD1k7FUWsgRqv1LR9Z6RVUUiFA+Hq8LIxtKprQFBP9AkciPvK1aPX39LrthKWw
xBjUa2Ohh5aRDpQlm/WHKvthdMsl97YS6B3fGTtETR+UhPYuSytJ71w/ePrkrm2X
mrZdFb85ihbSpYW4fRiyYSjHc1idCU5IR9xlU+1a2/UyzZQcLpct0EGaeInFW+Da
swESAJAWi4WyFcU9qHEKSjUHBerdFIIMhLKtVlGKQwL0ingRrhaxow9fkaKpozok
eQIDAQAB
-----END PUBLIC KEY-----
"""

def validate_signed_document(file_path, public_key_data):
    try:
        # Load the RSA public key from PEM format
        public_key = serialization.load_pem_public_key(
            public_key_data
        )

        # Read the signed document
        with open(file_path, "rb") as file:
            document_data = file.read()

        # Extract the original document data and signature
        original_document = document_data[:-public_key.key_size // 8]
        signature = document_data[-public_key.key_size // 8:]

        # Compute SHA-256 hash of the original document
        hash_algorithm = hashes.SHA256()
        hash_value = hashes.Hash(hash_algorithm)
        hash_value.update(original_document)
        digest = hash_value.finalize()

        # Verify the signature using the public key
        public_key.verify(
            signature,
            digest,
            padding.P
            .SS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )

        messagebox.showinfo("Validation Result", "Document signature is VALID")

    except Exception as e:
        messagebox.showerror("Validation Result", "Document signature is INVALID")

def browse_file_and_validate():
    file_path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")])
    if file_path:
        validate_signed_document(file_path, SAMPLE_PUBLIC_KEY)

# Create the main window
root = tk.Tk()
root.title("Digital Document Validator")

# Create a button for validating signed documents
validate_button = tk.Button(root, text="Browse Signed Document and Validate", command=browse_file_and_validate)
validate_button.pack(pady=10)

# Run the main event loop
root.mainloop()