# Use lightweight Python base image
FROM python:3.11-alpine

# Create required directories
RUN mkdir -p /home/data/output

# Copy text files into container
COPY data/ /home/data/

# Copy Python script
COPY scripts.py /app/scripts.py

# Create non-root user for better practice
RUN adduser -D appuser && \
    chown -R appuser:appuser /home/data /app

USER appuser

WORKDIR /app

# Run script automatically when container starts
CMD ["python", "scripts.py"]