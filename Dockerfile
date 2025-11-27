# Use Node.js base image (needed for your MCP server)
FROM node:20-slim

# Install Python
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy India Stock Exchange MCP server
COPY Indian-Stock-Exchange-MCP /app/Indian-Stock-Exchange-MCP

# Copy Python requirements and install
COPY requirements-deploy.txt .
RUN pip3 install --no-cache-dir -r requirements-deploy.txt

# Copy the HTTP wrapper
COPY mcp_http_wrapper_deploy.py .

# Expose port
EXPOSE 8000

# Run the HTTP wrapper
CMD ["python3", "mcp_http_wrapper_deploy.py"]
