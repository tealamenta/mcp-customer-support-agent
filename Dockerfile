FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends gcc && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY mcp_agent/ mcp_agent/
COPY data/knowledge/ data/knowledge/
COPY run.py .

RUN mkdir -p logs metrics data/database data/chroma

EXPOSE 8000

# The database and the vector index are built at container start; the first run
# downloads the sentence-transformers embedding model (network access required).
CMD ["sh", "-c", "python run.py seed && python run.py index && python run.py api"]
