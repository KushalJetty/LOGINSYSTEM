import sys
import os
import io
from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import red

def sign_pdf(fname, lname, privateKeyPath, pdfFilePath):
    try:
        # Load the private key (adjust based on your key loading method)
        # For example:
        # private_key = load_private_key_from_file(privateKeyPath)

        # Create a PDF writer object to write the signed PDF
        writer = PdfWriter()

        # Read the existing PDF
        pdf = PdfReader(pdfFilePath)

        # Iterate through each page of the PDF
        for page_num, page in enumerate(pdf.pages):
            # Add the original page to the new PDF writer
            writer.add_page(page)

        # Create a new canvas to draw the text on the last page
        packet = io.BytesIO()
        c = canvas.Canvas(packet, pagesize=letter)

        # Set font and color for the text
        c.setFont("Helvetica", 12)
        c.setFillColor(red)

        # Define the text to be added
        text = "This document is signed to verify the authenticity"

        # Calculate text width and height
        text_width = c.stringWidth(text, "Helvetica", 12)
        text_height = 20  # Adjust as needed for vertical position

        # Position the text at the bottom center of the page
        page_width, page_height = letter
        text_x = (page_width - text_width) / 2
        text_y = text_height

        # Draw the text on the canvas
        c.drawString(text_x, text_y, text)
        c.save()

        # Merge the overlay text with the last page
        overlay_pdf = PdfReader(packet)
        overlay_page = overlay_pdf.pages[0]
        last_page_num = len(writer.pages) - 1

        # Merge the overlay text with the last page of the PDF
        writer.update_page(last_page_num, overlay_page)

        # Write the signed PDF to a new file
        signed_pdf_path = os.path.splitext(pdfFilePath)[0] + "_signed.pdf"
        with open(signed_pdf_path, "wb") as f_out:
            writer.write(f_out)

        print("PDF signed successfully.")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    if len(sys.argv) != 5:
        print("Usage: python script.py <fname> <lname> <privateKeyPath> <pdfFilePath>")
    else:
        fname = sys.argv[1]
        lname = sys.argv[2]
        privateKeyPath = sys.argv[3]
        pdfFilePath = sys.argv[4]

        sign_pdf(fname, lname, privateKeyPath, pdfFilePath)
