import logging

from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from slack_bolt.context.say import Say

from src.adapters.llm import llm_client
from src.agents.exit_click import ExitClickAgent
from src.agents.offer_rank import OfferRankAgent
from src.agents.payment import PaymentAgent
from src.agents.classification import ClassificationAgent
from src.constants import PPC_DEVS
from src.persistence.embed_store import embed_store
from src.persistence.event_store import EventStore
from src.prompts import OFFER_RANK_AGENT_PROMPT, CLASSIFICATION_AGENT_PROMPT, PAYMENT_AGENT_PLAN_PROMPT
from src.runtime.engine import Engine
from src.schemas.interfaces import UserMessage
from src.config import settings
from src.runtime.reducer import reducer
from src.tools.executors.offer_rank_snapshot import OfferRankSnapshotToolExecutor
from src.tools.executors.rag_query import RagQueryToolExecutor
from src.tools.tool_registry import ToolRegistry, tool_registry

logger = logging.getLogger(__name__)

app = App(token=settings.SLACK_BOT_TOKEN)


def extract_message_data(message: dict) -> UserMessage:
    """Extract structured data from a Slack message event."""
    user_id = message.get("user")
    user_info_result = app.client.users_info(user=user_id)
    user_name = user_info_result["user"]["real_name"]

    return UserMessage(message=message["text"], user_name=user_name)


@app.event("message")
def handle_message_events(say: Say, message: dict):
    """Main handler for incoming Slack messages."""
    if message.get("thread_ts") is not None:
        logger.debug("Skipping event since its a thread")
        return

    message_data = extract_message_data(message)
    if message_data.user_name in PPC_DEVS:
        return


    tool_registry = ToolRegistry()
    tool_registry.set(OfferRankSnapshotToolExecutor())
    tool_registry.set(RagQueryToolExecutor(embed_store=embed_store))

    engine = Engine(reducer=reducer,
                    event_store=EventStore(),
                    embed_store=embed_store,
                    tool_registry=tool_registry)


    initial_state = {
        "user_request": message_data.message,
        "user_name": message_data.user_name,
        "user_interface": "slack",
        "messages": [],
        "next_agent": "ClassificationAgent"
    }

    run_id, final_state = engine.run(
        state=initial_state,
        agents=[
            ClassificationAgent(llm_client),
            OfferRankAgent(llm_client),
            PaymentAgent(llm_client),
            ExitClickAgent(llm_client),
        ],
    )

    # todo reply in better forma on slack
    say(text=str(final_state), thread_ts=message["ts"])


def run():
    handler = SocketModeHandler(app, app_token=settings.SLACK_APP_TOKEN)
    handler.start()


if __name__ == "__main__":
    run()