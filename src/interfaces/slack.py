import logging

from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from slack_bolt.context.say import Say

from src.agents.request_classification import ClassificationAgent
from src.constants import UserInterface, PPC_DEVS
from src.depedencies import llm_client
from src.engine import Engine
from src.services.message_service import MessageService
from src.schemas.interfaces import UserMessage
from src.config import settings
from src.state.reducer import reducer
from src.state.store import InMemoryStore

logger = logging.getLogger(__name__)

app = App(token=settings.SLACK_BOT_TOKEN)

def extract_message_data(message: dict) -> UserMessage:
    """Extract structured data from a Slack message event."""
    user_id = message["user"]
    user_info_result = app.client.users_info(user=user_id)
    user_name = user_info_result["user"]["real_name"]

    return UserMessage(
        message=message["text"],
        user_name=user_name
    )

def render_for_slack(state):
    if "errors" in state:
        return "Something went wrong. Our team has been notified."

    if "classification" in state:
        return f"This looks like a {state['classification']['domain']} issue."

    return "Thanks, we’re looking into it."

@app.event("message")
def handle_message_events(say: Say, message: dict):
    """Main handler for incoming Slack messages."""
    if message.get("thread_ts") is not None:
        logger.debug("Skipping event since its a thread")
        return

    message_data = extract_message_data(message)
    if message_data.user_name in PPC_DEVS:
        return


    store = InMemoryStore()
    engine = Engine(
        reducer=reducer,
        store=store

    )

    initial_state = {
        "request": message_data.message,
        "user_name": message_data.user_name,
        "user_interface": "slack",
        "messages": []
    }

    final_state = engine.run(
        initial_state=initial_state,
        agents=[
            ClassificationAgent(llm_client),
            # PaymentAgent(llm_client),
            # ExitClickAgent(llm_client),
        ],
    )

    say(text=final_state, thread_ts=message["ts"])


def run():
    handler = SocketModeHandler(app, app_token=settings.SLACK_APP_TOKEN)
    handler.start()

