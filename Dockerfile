FROM python:3.9-slim

RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    poppler-utils \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .

# Installer package par package avec retry
RUN pip install --no-cache-dir --timeout 600 --retries 5 --upgrade pip
RUN pip install --no-cache-dir --timeout 600 --retries 5 flask==2.3.3
RUN pip install --no-cache-dir --timeout 600 --retries 5 flask-cors==4.0.0
RUN pip install --no-cache-dir --timeout 600 --retries 5 pytesseract==0.3.10
RUN pip install --no-cache-dir --timeout 600 --retries 5 opencv-python-headless==4.8.1.78
RUN pip install --no-cache-dir --timeout 600 --retries 5 pdf2image==1.16.3
RUN pip install --no-cache-dir --timeout 600 --retries 5 PyMuPDF==1.23.8
RUN pip install --no-cache-dir --timeout 600 --retries 5 numpy==1.24.3
RUN pip install --no-cache-dir --timeout 600 --retries 5 pillow==10.0.1

COPY . .

ENV TESSERACT_CMD=/usr/bin/tesseract
ENV POPPLER_PATH=/usr/bin

EXPOSE 5000

CMD ["python", "pp.py"]