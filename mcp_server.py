from mcp.server.fastmcp import FastMCP

mcp = FastMCP("CityMCP", log_level="ERROR")


cities = {
    "paris": "Paris is the capital of France, known for the Eiffel Tower, art museums, and cafe culture.",
    "tokyo": "Tokyo is the capital of Japan, known for advanced technology, busy districts, and historic temples.",
    "cairo": "Cairo is the capital of Egypt, known for the Nile river and proximity to the pyramids of Giza.",
    "new_york": "New York City is a major city in the United States, known for Times Square, Wall Street, and Central Park.",
    "istanbul": "Istanbul is a major city in Turkey spanning Europe and Asia, known for rich history and the Bosphorus.",
    "dubai": "Dubai is a major city in the UAE, known for modern architecture, desert climate, and global business hubs.",
}


from pydantic import Field
from mcp.server.fastmcp.prompts import base


@mcp.tool(
    name="read_city_info",
    description="Read city information and return it as a string.",
)
def read_city(
    city_id: str = Field(description="Id of the city to read"),
):
    if city_id not in cities:
        raise ValueError(f"City with id {city_id} not found")

    return cities[city_id]


@mcp.tool(
    name="edit_city_info",
    description="Edit city information by replacing a string in the city content with a new string.",
)
def edit_city(
    city_id: str = Field(description="Id of the city that will be edited"),
    old_str: str = Field(
        description="The text to replace. Must match exactly, including whitespace"
    ),
    new_str: str = Field(
        description="The new text to insert in place of the old text"
    ),
):
    if city_id not in cities:
        raise ValueError(f"City with id {city_id} not found")

    cities[city_id] = cities[city_id].replace(old_str, new_str)


@mcp.resource("cities://all", mime_type="application/json")
def list_cities() -> list[str]:
    return list(cities.keys())


@mcp.resource("cities://{city_id}", mime_type="text/plain")
def fetch_city(city_id: str) -> str:
    if city_id not in cities:
        raise ValueError(f"City with id {city_id} not found")
    return cities[city_id]


@mcp.prompt(
    name="format",
    description="Rewrites the city information in Markdown format.",
)
def format_city(
    city_id: str = Field(description="Id of the city to format"),
) -> list[base.Message]:
    prompt = f"""
    Your goal is to reformat city information to be written with markdown syntax.

    The id of the city you need to reformat is:
    <city_id>
    {city_id}
    </city_id>

    Add in headers, bullet points, tables, etc as necessary. Feel free to add extra text, but do not change meaning.
    Use the 'edit_city_info' tool to edit the city content. After it has been edited, respond with the final version only.
    """

    return [base.UserMessage(prompt)]


if __name__ == "__main__":
    mcp.run(transport="stdio")
