from flask import Flask, request, jsonify
from flask_cors import CORS
import pytesseract
import cv2
import numpy as np
from pdf2image import convert_from_path
import fitz  # PyMuPDF
import tempfile
import os

app = Flask(__name__)
CORS(app)
# Définir le chemin vers Tesseract
#pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
pytesseract.pytesseract.tesseract_cmd = os.getenv('TESSERACT_CMD', '/usr/bin/tesseract')


def extract_text_from_pdf(pdf_path, poppler_path=None):
    """Extraction de texte à partir d'un PDF :
       - 1. Essaye extraction directe (si texte natif)
       - 2. Si vide → OCR sur chaque page
    """
    text = ""

    # 1. Extraction directe avec PyMuPDF
    with fitz.open(pdf_path) as doc:
        for i, page in enumerate(doc):
            page_text = page.get_text("text").strip()
            if not page_text:
                # fallback blocks
                blocks = page.get_text("blocks")
                page_text = "\n".join([b[4] for b in blocks if b[4].strip()])
            if page_text:
                text += f"\n{page_text}\n"

    # 2. Si rien trouvé → OCR
    if not text.strip():
        pages = convert_from_path(pdf_path, dpi=300, poppler_path=poppler_path)
        for page in pages:
            open_cv_image = cv2.cvtColor(np.array(page), cv2.COLOR_RGB2BGR)
            gray = cv2.cvtColor(open_cv_image, cv2.COLOR_BGR2GRAY)
            page_text = pytesseract.image_to_string(gray)
            text += f"\n{page_text}\n"

    return text


@app.route("/extract", methods=["POST"])
def extract_pdf():
    """
    Endpoint pour extraire le texte d'un PDF uploadé.
    Retourne une liste (chaque élément = une ligne).
    """
    if "file" not in request.files:
        return jsonify({"error": "Aucun fichier fourni"}), 400

    file = request.files["file"]

    if not file.filename.endswith(".pdf"):
        return jsonify({"error": "Le fichier doit être un PDF"}), 400

    # Sauvegarder temporairement le fichier
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        file.save(tmp.name)
        tmp_path = tmp.name

    try:
        #poppler_path = r"C:\Users\Emna\Desktop\remplir_contrat\poppler-25.07.0\Library\bin"
        poppler_path = os.getenv('POPPLER_PATH', '/usr/bin')
        text = extract_text_from_pdf(tmp_path, poppler_path=poppler_path)

        # Transformer en liste de lignes (supprimer les vides)
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        return jsonify({"lines": lines})
    finally:
        # Nettoyage du fichier temporaire
        os.remove(tmp_path)


if __name__ == "__main__":
    app.run(debug=True, port=5000, ssl_context=('ssl/contratouktaw.crt', 'ssl/contratouktaw.key'))
