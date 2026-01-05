from src.runtime.state import GlobalState
from src.schemas.events.base import Event


class InputParsingAgent(Agent):
    def propose(self, state: GlobalState) -> list[Event]:
        llm_output = self.client.chat.completions.create(
            model=self.settings.LLM_MODEL,
            response_model=ParsedInput,
            messages=[
                {"role": "system", "content": PARSING_PROMPT},
                {"role": "user", "content": state["user_request"]},
            ],
        )

        events = []
        if llm_output.product_id:
            events.append(ProductIdExtractedEvent(product_id=llm_output.product_id))

        return events