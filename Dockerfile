FROM python:3.9-slim

# Create a non-root user
RUN useradd -m -u 1000 user
WORKDIR /app

# Install dependencies
COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir --upgrade -r requirements.txt

# Copy all application files (including the static folder)
COPY --chown=user . .

# Switch to non-root user
USER user
ENV PATH="/home/user/.local/bin:$PATH"

# Expose port
EXPOSE 7860

# Command to run uvicorn
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "7860"]
