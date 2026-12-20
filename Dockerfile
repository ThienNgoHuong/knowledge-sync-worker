# Use Python 3.11 as the base image.
FROM python:3.11-slim

# Set the working directory inside the container.
WORKDIR /app

# Configure Python for container logging.
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Copy dependencies first to improve build caching.
COPY requirements.txt .

# Install Python dependencies.
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application source code.
COPY main.py .
COPY src/ ./src/

# Run the pipeline once, then exit.
CMD ["python", "main.py"]