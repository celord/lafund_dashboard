FROM mcr.microsoft.com/devcontainers/python:3.11-bullseye

# Install Node.js
RUN curl -fsSL https://deb.nodesource.com/setup_18.x | bash - && \
    apt-get install -y nodejs

# Set working directory
WORKDIR /workspace

# Install Python dependencies
COPY backend/requirements.txt ./backend/
RUN pip install --upgrade pip setuptools wheel && \
    pip install -r backend/requirements.txt

# Install Node dependencies
COPY frontend/package*.json ./frontend/
RUN cd frontend && npm ci

EXPOSE 8000 3000

CMD ["/bin/bash"]
