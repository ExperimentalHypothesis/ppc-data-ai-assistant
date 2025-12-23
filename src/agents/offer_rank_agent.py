
import json
from instructor import Instructor, AsyncInstructor
from src.agents.base import Agent
from src.config import Settings
from src.depedencies import llm_client
from src.prompts import OFFER_RANK_PROMPT
from src.agents.tools.dummy_tools import DUMMY_TOOL_SCHEMAS, DUMMY_TOOL_MAPPING


class OfferRankAgent(Agent):
    def __init__(self,
                 client: Instructor | AsyncInstructor,
                 prompt: str | None = None,
                 settings: Settings| None = None):
        super().__init__(client, settings)
        self.prompt = prompt or OFFER_RANK_PROMPT

    def solve(self, request: str) -> str:
        """Handles offer-rank related requests by potentially using tools."""
        
        # noinspection PyTypeChecker
        response = self.client.chat.completions.create(
            model=self.settings.LLM_MODEL,
            # response_model is removed to allow for tool calls
            tools=DUMMY_TOOL_SCHEMAS,
            tool_choice="auto",
            max_retries=3,
            messages=[
                {"role": "system", "content": self.prompt},
                {"role": "user", "content": request},
            ],
        )

        response_message = response.choices[0].message
        tool_calls = response_message.tool_calls

        if tool_calls:
            # For this demo, we execute the first tool call and return its result.
            tool_call = tool_calls[0]
            function_name = tool_call.function.name
            function_to_call = DUMMY_TOOL_MAPPING[function_name]
            function_args = json.loads(tool_call.function.arguments)
            
            # Call the function with the provided arguments
            function_response = function_to_call(**function_args)
            return f"[Tool Call] Function: {function_name}, Arguments: {function_args}\n[Tool Response] {function_response}"

        # If no tool was called, return the text response
        return response_message.content


if __name__ == "__main__":
    agent = OfferRankAgent(client=llm_client)
    # Test a request that should trigger a tool
    resp = agent.solve("what is the current time?")
    print(resp)
    # Test a request that should trigger the other tool
    resp2 = agent.solve("can you find the product 'super-widget'?")
    print(resp2)