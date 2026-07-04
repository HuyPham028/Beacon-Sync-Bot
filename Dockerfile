FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY scraper/ scraper/
COPY vectorstore/ vectorstore/
COPY main.py .

# Baked-in defaults, seeded into data/ on first boot only — see entrypoint.sh.
# Needed because a Render disk mounted at /app/data starts empty and would
# otherwise shadow the 50 already-tracked articles' state.
COPY data/ data_seed/
RUN mkdir -p data

COPY entrypoint.sh .
RUN chmod +x entrypoint.sh

ENTRYPOINT ["./entrypoint.sh"]
CMD ["python", "main.py"]
