# FinDoc AI — ek click deploy ke liye ready (Render / HF Spaces / koi bhi Docker host)
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py rag.py ./
COPY static ./static
COPY samples ./samples

# Sample PDF repo me pehle se hain; phir bhi fresh bana lo taaki
# image hamesha complete rahe.
RUN python samples/make_samples.py

# Render/HF PORT env dete hain; local me 8000.
ENV PORT=8000
EXPOSE 8000
CMD ["sh", "-c", "uvicorn app:app --host 0.0.0.0 --port ${PORT}"]
