FROM python:3.11-slim

WORKDIR /app
COPY pyproject.toml README.md ./
COPY entia_mcp/ ./entia_mcp/
RUN pip install --no-cache-dir .

# stdio bridge to the hosted server https://mcp.entia.systems/mcp
# Run with: docker run -i -e ENTIA_API_KEY=entia_live_... <image>
ENV ENTIA_API_KEY=""
ENV ENTIA_MCP_URL="https://mcp.entia.systems/mcp"
ENV ENTIA_TIMEOUT="30"

CMD ["entia-mcp-server"]
