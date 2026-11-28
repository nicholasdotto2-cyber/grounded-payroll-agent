"""Server MCP minimo per la prova del giro stdio."""

from mcp.server import MCPServer

server = MCPServer("echo")


@server.tool()
def add(a: int, b: int) -> int:
    """Somma due interi."""
    return a + b


if __name__ == "__main__":
    server.run("stdio")
