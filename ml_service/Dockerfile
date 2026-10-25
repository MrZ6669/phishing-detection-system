FROM python:3.11-slim

WORKDIR /workspace

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install python requirements
COPY ml_service/requirements.txt /workspace/ml_service/requirements.txt
COPY mail/requirements.txt /workspace/mail/requirements.txt
COPY link/requirements.txt /workspace/link/requirements.txt

RUN pip install --no-cache-dir -r /workspace/ml_service/requirements.txt

# Copy source trees
COPY mail /workspace/mail
COPY link /workspace/link
COPY ml_service /workspace/ml_service

EXPOSE 8001

CMD ["uvicorn", "ml_service.app.main:app", "--host", "0.0.0.0", "--port", "8001"]
