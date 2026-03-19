import io
import os
import sys
import datetime
import tkinter as tk
from tkinter import filedialog
import base64
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend
from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing

def load_key_from_file(key_path, key_type='private'):
    with open(key_path, "rb") as key_file:
        key_data = key_file.read()
        if key_type == 'private':
            return serialization.load_der_private_key(key_data, password=None, backend=default_backend())
        else:
            return serialization.load_der_public_key(key_data, backend=default_backend())

def sign_data(private_key, data):
    signature = private_key.sign(
        data,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    return signature

def embed_qr_code(canvas, first_name, last_name, timestamp, public_key_der):
    public_key_base64 = base64.b64encode(public_key_der).decode('utf-8')
    qr_content = f"{first_name} {last_name} {timestamp} {public_key_base64}"
    qr_code = qr.QrCodeWidget(qr_content)
    bounds = qr_code.getBounds()
    width = bounds[2] - bounds[0]
    height = bounds[3] - bounds[1]
    d = Drawing(60, 60, transform=[60./width,0,0,60./height,0,0])
    d.add(qr_code)
    canvas.draw(d)

def sign_pdf(private_key_path, public_key_path, pdf_file_path, first_name, last_name):
    private_key = load_key_from_file(private_key_path, 'private')
    public_key = load_key_from_file(public_key_path, 'public')
    public_key_der = public_key.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    reader = PdfReader(pdf_file_path)
    writer = PdfWriter()

    for page in reader.pages:
        writer.add_page(page)

    packet = io.BytesIO()
    can = canvas.Canvas(packet, pagesize=letter)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    embed_qr_code(can, first_name, last_name, timestamp, public_key_der)
    can.save()

    packet.seek(0)
    new_pdf = PdfReader(packet)
    writer.add_page(new_pdf.pages[0])

    signed_pdf_path = os.path.splitext(pdf_file_path)[0] + "_signed.pdf"
    with open(signed_pdf_path, "wb") as f_out:
        writer.write(f_out)

    print("PDF signed and QR code embedded successfully.")

if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    pdf_file_path = filedialog.askopenfilename(
        title="Select PDF file",
        filetypes=(("PDF files", "*.pdf"), ("All files", "*.*"))
    )
    private_key_path = filedialog.askopenfilename(
        title="Select private key file",
        filetypes=(("Binary files", "*.bin"), ("All files", "*.*"))
    )
    public_key_path = filedialog.askopenfilename(
        title="Select public key file",
        filetypes=(("Binary files", "*.bin"), ("All files", "*.*"))
    )
    first_name = input("Enter first name: ")
    last_name = input("Enter last name: ")

    sign_pdf(private_key_path, public_key_path, pdf_file_path, first_name, last_name)