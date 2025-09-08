from typing import Any
import httpx
from mcp.server.fastmcp import FastMCP

#initialize FastMCP instance
mcp = FastMCP("weather")

# Create the Echo server
echo_mcp = FastMCP(name="EchoServer", stateless_http=True)

#Constants
NWS_API_BASE = "https://api.weather.gov"
USER_AGENT = "weather-app/1.0"

async def make_nws_request(url:str) -> dict[str,Any] | None:
    """Make a request to the NWS API with proper error handling."""
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/geo+json"
    }
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers=headers, timeout=30.0)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return None
        
def format_alert(feature:dict) -> str:
    """Format a weather alert feature into a readable string."""
    properties = feature["properties"]
    return f"""
        Event:{properties.get('event','Unknown')}
        Area:{properties.get('areaDesc','Unknown')}
        Severity:{properties.get('severity','Unknown')}
        Description:{properties.get('description','No description')}
        Instruction:{properties.get('instruction','No instructions')}
        """
@mcp.tool()
async def get_weather_alerts(state:str) -> str:
    """Get active weather alerts for a given state.
    Args:
        state (str): The two-letter state code (e.g., 'CA' for California).
    """
   
    url = f"{NWS_API_BASE}/alerts/active/area/{state}"
    data = await make_nws_request(url)
    if not data or "features" not in data or not data["features"]:
        return f"No active weather alerts for {state}."
    
    alerts = [format_alert(feature) for feature in data["features"]]
    return "\n --- \n".join(alerts)

@mcp.resource("echo://{message}")
def echo_resource(message: str) -> str:
    """A simple echo resource
        Echo a message as a resource
    """
    return f"Resource echo: {message}"