from src.constants import Tool, TOOL_TO_CLASS_MAP


def get_tools_description(tools: list[Tool] | None = None) -> str:
    """
    Get descriptions for all provided tools, used for describing agent tool choice models
    """
    if tools is None:
        tools = list(Tool)

    descriptions = []
    for tool in tools:
        tool_class = TOOL_TO_CLASS_MAP[tool].TOOL
        descriptions.append(f"{tool_class['name']}: {tool_class['description']}")

    return "\n".join(descriptions)

