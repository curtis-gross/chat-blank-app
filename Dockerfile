FROM python:3.9-slim

WORKDIR /app

# Copy requirements first to leverage cache
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy all files
COPY . .

# Ensure port environment variable is handled
ENV PORT 80
EXPOSE 80

CMD ["python3", "server.py"]
