from mcp.server.fastmcp import FastMCP

# --- INITIALISATION MCP ---
mcp = FastMCP(
    name="sayHello",
)

# --- OUTIL EXISTANT ---
@mcp.tool()
def say_hello(name: str) -> str:
    return f"Hello to {name}!"

# --- FONCTIONS MATHEMATIQUES ---
def add(a: float, b: float) -> float:
    """Retourne la somme de a et b."""
    return a + b

def subtract(a: float, b: float) -> float:
    """Retourne la différence entre a et b."""
    return a - b

def multiply(a: float, b: float) -> float:
    """Retourne le produit de a et b."""
    return a * b

def divide(a: float, b: float) -> float:
    """Retourne la division de a par b. Lève une erreur si b = 0."""
    if b == 0:
        raise ZeroDivisionError("Division par zéro")
    return a / b

# --- TOOLS MCP POUR LES FONCTIONS MATHÉMATIQUES ---
@mcp.tool()
def add_tool(a: float, b: float) -> float:
    return add(a, b)

@mcp.tool()
def subtract_tool(a: float, b: float) -> float:
    return subtract(a, b)

@mcp.tool()
def multiply_tool(a: float, b: float) -> float:
    return multiply(a, b)

@mcp.tool()
def divide_tool(a: float, b: float) -> float:
    return divide(a, b)

# --- LANCEMENT MCP ---
if __name__ == "__main__":
    mcp.run(transport="stdio")
