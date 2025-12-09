from mcp.server.fastmcp import FastMCP
import os
import json
from datetime import datetime

mcp = FastMCP(name="flights_info")
FLIGHTS_PATH = os.path.join(os.path.dirname(__file__), "flights.json")

def _load_flights():
    with open(FLIGHTS_PATH, "r", encoding="utf-8") as f:
        return json.load(f).get("flights", [])
    

@mcp.resource("flights://today")
def flights_resource():
    """
    Resource qui expose la liste des vols du jour.
    L'URL 'flights://today' sera visible par Copilot/Claude.
    """
    with open(FLIGHTS_PATH, "r", encoding="utf-8") as f:
        return f.read()


@mcp.tool()
def find_flight(flight_number: str) -> str:
    """Trouve un vol par son numéro (ex: AF1234)"""
    flights = _load_flights()
    for flight in flights:
        if flight.get("flight_number", "").upper() == flight_number.upper():
            return f"""✈️
            Vol {flight["flight_number"]} ({flight["airline"]})
            {flight["departure_city"]} → {flight["arrival_city"]}
            Départ : {flight["departure_time"]} | Arrivée :
{flight["arrival_time"]}
            Statut : {flight["status"]}
            """
    return f"Vol {flight_number} non trouvé aujourd'hui."

if __name__ == "__main__":
    mcp.run(transport="stdio")

@mcp.tool()
def flights_to(destination: str) -> str:
    """Liste tous les vols à destination d'une ville aujourd'hui."""
    flights = _load_flights()
    matches = [f for f in flights if destination.lower() in f["arrival_city"].lower()]
    if not matches:
        return f"Aucun vol trouvé vers {destination.title()} aujourd'hui."
    result = f"Vols vers {destination.title()} ({len(matches)} trouvé(s)) :\n\n"
    for f in matches:
        result += f"• {f['flight_number']} ({f['airline']}) → {f['arrival_city']} à {f['arrival_time']} – {f['status']}\n"
    return result.strip()

# ──────────────────────────────────────────────────────────────
# TOOL C : vols par statut (retardé, disponible, réservé…)
# ──────────────────────────────────────────────────────────────
@mcp.tool()
def flights_with_status(status: str) -> str:
    """
    Retourne tous les vols ayant un statut particulier
    (ex : 'retardé', 'disponible', 'réservé'…).
    """
    flights = _load_flights()
    status_lower = status.lower()

    matches = [
        f for f in flights
        if f.get("status", "").lower() == status_lower
    ]

    if not matches:
        return f"Aucun vol avec le statut '{status}' aujourd'hui."

    result = f"Vols avec le statut '{status}' ({len(matches)} trouvé(s)) :\n\n"
    for f in matches:
        result += (
            f"• {f['flight_number']} ({f['airline']}) "
            f"{f['departure_city']} → {f['arrival_city']} "
            f"à {f['departure_time']} – {f['status']}\n"
        )
    return result.strip()


# ──────────────────────────────────────────────────────────────
# TOOL D : logique métier – prochain vol entre deux villes
# ──────────────────────────────────────────────────────────────
@mcp.tool()
def next_flight(departure_city: str, arrival_city: str) -> str:
    """
    Propose le prochain vol entre deux villes aujourd'hui.
    - filtre sur departure_city & arrival_city (match partiel, insensible à la casse)
    - ignore les vols annulés si ce statut existe
    - choisit le vol avec l'horaire de départ le plus tôt
    """
    flights = _load_flights()

    dep_lower = departure_city.lower()
    arr_lower = arrival_city.lower()

    candidates = []
    for f in flights:
        if dep_lower in f["departure_city"].lower() and arr_lower in f["arrival_city"].lower():
            # On ignore les vols annulés si ce statut est présent
            if f.get("status", "").lower() in ("annulé", "annule", "canceled", "cancelled"):
                continue

            # On parse l'heure de départ pour comparer
            try:
                dep_time = datetime.strptime(f["departure_time"], "%H:%M")
            except Exception:
                # Si le format est bizarre, on le met en fin de liste
                dep_time = datetime.max
            candidates.append((dep_time, f))

    if not candidates:
        return (
            f"Aucun vol disponible trouvé aujourd'hui entre "
            f"{departure_city.title()} et {arrival_city.title()}."
        )

    # On prend le vol avec l'heure de départ la plus proche
    candidates.sort(key=lambda x: x[0])
    _, best = candidates[0]

    return (
        "✨ Prochain vol recommandé :\n\n"
        f"• {best['flight_number']} ({best['airline']})\n"
        f"  {best['departure_city']} → {best['arrival_city']}\n"
        f"  Départ : {best['departure_time']} | Arrivée : {best['arrival_time']}\n"
        f"  Statut : {best['status']}"
    )

# Lancement
if __name__ == "__main__":
    mcp.run(transport="stdio") 