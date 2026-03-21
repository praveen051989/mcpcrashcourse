from typing import Any
import httpx
from mcp.server.fastmcp import FastMCP

#Initilize FastMCP Server
mcp= FastMCP("weather")

#Constants
NWS_API_BASE = "https://api.weather.gov"
USER_AGENT = "weather-app/1.0"

async def make_new_request(url: str) -> dict[str,Any] | None:
    """ Make a request to the NWS API with proper error handling
    """
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "applicsation/geo+json"
    }
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                url,headers=headers,timeout=30.0
            )
            response.raise_for_status()
            return response.json()
        except Exception:
            return None    

def format_alert(feature: dict) -> str:
    """
    Format an alert feature into a readable string
    """          
    props= feature['properties']
    return f"""
     Event: {props.get('event','Unknown')}
     Area: {props.get('areaDesc','Unknown')}
     Severity: {props.get('severity','Unknown')}
     Description: {props.get('description','No description avaliable')}
     Instructions: {props.get('instruction','No specific instructions provided')}
    """  

@mcp.tool()
async def get_alerts(state: str) -> str:
    """
    Get whather alerts for a US State

    Args:
         State: Two-letter US state code(e.g. CA,NY)
    """
    url= f"{NWS_API_BASE}/alerts/active/area/{state}"
    data= await make_new_request(url)

    if not data or "features" not in data:
        return "Unable to fetch alerts or no alerts found."

    alerts=[format_alert(feature) for feature in data["features"]]
    return "\n---\n".join(alerts)    

# Add a dynamic greeting resource
@mcp.resource("greeting://{name}")
def get_greeting(name: str) -> str:
    """Get a personalized greeting"""
    return f"Hello, {name}!"


@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    return a + b


# Add a prompt
@mcp.prompt()
def greet_user(name: str, style: str = "friendly") -> str:
    """Generate a greeting prompt"""
    styles = {
        "friendly": "Please write a warm, friendly greeting",
        "formal": "Please write a formal, professional greeting",
        "casual": "Please write a casual, relaxed greeting",
    }

    return f"{styles.get(style, styles['friendly'])} for someone named {name}."        


@mcp.resource("config://app")
def get_config() -> str:
    """Static Configuration data."""
    # This would normally read from disk
    return "App Configuration here"    
