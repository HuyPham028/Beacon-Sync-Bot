FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY scraper/ scraper/
COPY vectorstore/ vectorstore/
COPY data/ data/
COPY main.py .

CMD ["python", "main.py"]
