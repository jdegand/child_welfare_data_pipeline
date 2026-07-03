FROM python:3.11-slim

WORKDIR /app

# Install requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Create the data output directory inside the container
RUN mkdir -p /app/data

# Copy your pipeline script from the host directory
COPY scripts/pipeline.py ./scripts/pipeline.py

CMD ["python", "scripts/pipeline.py"]
