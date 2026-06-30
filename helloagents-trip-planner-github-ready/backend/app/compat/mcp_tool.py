"""Local compatibility MCPTool for the chapter 13 trip planner.

The published hello-agents package used by this environment no longer exports
MCPTool. This small adapter implements the subset this project needs and calls
Amap Web APIs directly.
"""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

import httpx
from hello_agents.tools import Tool, ToolParameter
from hello_agents.tools.response import ToolResponse


class _AmapActionTool(Tool):
    def __init__(self, parent: "MCPTool", action_name: str, description: str):
        super().__init__(name=f"{parent.name}_{action_name}", description=description)
        self.parent = parent
        self.action_name = action_name

    def get_parameters(self) -> List[ToolParameter]:
        # Keep a permissive schema; DeepSeek/OpenAI function calling can pass
        # whichever parameters the Amap endpoint needs.
        return [
            ToolParameter(name="keywords", type="string", description="Search keywords", required=False),
            ToolParameter(name="city", type="string", description="City name", required=False),
            ToolParameter(name="citylimit", type="string", description="Limit results to city", required=False),
            ToolParameter(name="address", type="string", description="Address", required=False),
            ToolParameter(name="id", type="string", description="POI id", required=False),
            ToolParameter(name="origin_address", type="string", description="Origin address", required=False),
            ToolParameter(name="destination_address", type="string", description="Destination address", required=False),
            ToolParameter(name="origin_city", type="string", description="Origin city", required=False),
            ToolParameter(name="destination_city", type="string", description="Destination city", required=False),
        ]

    def run(self, parameters: Dict[str, Any]) -> ToolResponse:
        return ToolResponse.success(text=self.parent.call_tool(self.action_name, parameters))


class MCPTool(Tool):
    def __init__(
        self,
        name: str,
        description: str = "Amap service",
        server_command: Optional[List[str]] = None,
        env: Optional[Dict[str, str]] = None,
        auto_expand: bool = True,
    ):
        super().__init__(name=name, description=description, expandable=auto_expand)
        self.server_command = server_command or []
        self.env = env or {}
        self.api_key = self.env.get("AMAP_MAPS_API_KEY") or self.env.get("AMAP_API_KEY")
        self._available_tools = [
            {"name": "maps_text_search", "description": "Search Amap POIs"},
            {"name": "maps_weather", "description": "Query Amap weather"},
            {"name": "maps_geo", "description": "Geocode an address"},
            {"name": "maps_search_detail", "description": "Get POI detail"},
            {"name": "maps_direction_walking_by_address", "description": "Walking route by address"},
            {"name": "maps_direction_driving_by_address", "description": "Driving route by address"},
            {"name": "maps_direction_transit_integrated_by_address", "description": "Transit route by address"},
        ]

    def get_parameters(self) -> List[ToolParameter]:
        return [
            ToolParameter(name="action", type="string", description="Action, usually call_tool", required=True),
            ToolParameter(name="tool_name", type="string", description="Amap tool name", required=True),
            ToolParameter(name="arguments", type="object", description="Tool arguments", required=False),
        ]

    def get_expanded_tools(self) -> List[Tool]:
        return [
            _AmapActionTool(self, item["name"], item["description"])
            for item in self._available_tools
        ]

    def run(self, parameters: Dict[str, Any]) -> ToolResponse:
        tool_name = parameters.get("tool_name") or parameters.get("name")
        arguments = parameters.get("arguments") or {}
        if not tool_name:
            return ToolResponse.error(code="INVALID_PARAMS", message="Missing tool_name")
        return ToolResponse.success(text=self.call_tool(tool_name, arguments))

    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        if not self.api_key:
            return json.dumps({"status": "0", "info": "AMAP_API_KEY is missing"}, ensure_ascii=False)

        try:
            if tool_name == "maps_text_search":
                return self._get("https://restapi.amap.com/v3/place/text", {
                    "keywords": arguments.get("keywords", ""),
                    "city": arguments.get("city", ""),
                    "citylimit": str(arguments.get("citylimit", "true")).lower(),
                    "offset": "10",
                    "page": "1",
                    "extensions": "all",
                    "output": "JSON",
                })
            if tool_name == "maps_weather":
                return self._get("https://restapi.amap.com/v3/weather/weatherInfo", {
                    "city": arguments.get("city", ""),
                    "extensions": "all",
                    "output": "JSON",
                })
            if tool_name == "maps_geo":
                return self._get("https://restapi.amap.com/v3/geocode/geo", {
                    "address": arguments.get("address", ""),
                    "city": arguments.get("city", ""),
                    "output": "JSON",
                })
            if tool_name == "maps_search_detail":
                return self._get("https://restapi.amap.com/v3/place/detail", {
                    "id": arguments.get("id", ""),
                    "output": "JSON",
                })
            if tool_name == "maps_direction_walking_by_address":
                origin = self._geocode_location(arguments.get("origin_address", ""), arguments.get("origin_city"))
                destination = self._geocode_location(arguments.get("destination_address", ""), arguments.get("destination_city"))
                return self._get("https://restapi.amap.com/v3/direction/walking", {
                    "origin": origin,
                    "destination": destination,
                    "output": "JSON",
                })
            if tool_name == "maps_direction_driving_by_address":
                origin = self._geocode_location(arguments.get("origin_address", ""), arguments.get("origin_city"))
                destination = self._geocode_location(arguments.get("destination_address", ""), arguments.get("destination_city"))
                return self._get("https://restapi.amap.com/v3/direction/driving", {
                    "origin": origin,
                    "destination": destination,
                    "output": "JSON",
                })
            if tool_name == "maps_direction_transit_integrated_by_address":
                origin = self._geocode_location(arguments.get("origin_address", ""), arguments.get("origin_city"))
                destination = self._geocode_location(arguments.get("destination_address", ""), arguments.get("destination_city"))
                return self._get("https://restapi.amap.com/v3/direction/transit/integrated", {
                    "origin": origin,
                    "destination": destination,
                    "city": arguments.get("origin_city") or arguments.get("city", ""),
                    "cityd": arguments.get("destination_city") or arguments.get("city", ""),
                    "output": "JSON",
                })
            return json.dumps({"status": "0", "info": f"Unsupported tool: {tool_name}"}, ensure_ascii=False)
        except Exception as exc:
            return json.dumps({"status": "0", "info": str(exc)}, ensure_ascii=False)

    def _get(self, url: str, params: Dict[str, Any]) -> str:
        clean = {k: v for k, v in params.items() if v is not None and v != ""}
        clean["key"] = self.api_key
        with httpx.Client(timeout=20) as client:
            response = client.get(url, params=clean)
            response.raise_for_status()
            return json.dumps(response.json(), ensure_ascii=False)

    def _geocode_location(self, address: str, city: Optional[str] = None) -> str:
        raw = self._get("https://restapi.amap.com/v3/geocode/geo", {
            "address": address,
            "city": city or "",
            "output": "JSON",
        })
        data = json.loads(raw)
        geocodes = data.get("geocodes") or []
        if not geocodes:
            return address
        return geocodes[0].get("location") or address
