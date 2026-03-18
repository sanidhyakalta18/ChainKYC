FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# System deps: Tesseract + minimal build tools
RUN apt-get update && \
    apt-get install -y --no-install-recommends tesseract-ocr libgl1 && \
    rm -rf /var/lib/apt/lists/*

# Copy project
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app

EXPOSE 8501

CMD ["streamlit", "run", "streamlit_app.py", "--server.port=8501", "--server.address=0.0.0.0"]

