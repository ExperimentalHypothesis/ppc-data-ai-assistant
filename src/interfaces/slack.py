import logging

from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from slack_bolt.context.say import Say

from src.constants import UserInterface, PPC_DEVS
from src.services.message_service import MessageService
from src.schemas.interfaces import UserMessage
from src.config import settings

logger = logging.getLogger(__name__)

app = App(token=settings.SLACK_BOT_TOKEN)

service = MessageService(UserInterface.SLACK)

def extract_message_data(message: dict) -> UserMessage:
    """Extract structured data from a Slack message event."""
    user_id = message["user"]
    user_info_result = app.client.users_info(user=user_id)
    user_name = user_info_result["user"]["real_name"]

    return UserMessage(
        message=message["text"],
        user_name=user_name
    )


@app.event("message")
def handle_message_events(say: Say, message: dict):
    """Main handler for incoming Slack messages."""
    if message.get("thread_ts") is not None:
        logger.debug("Skipping event since its a thread")
        return

    message_data = extract_message_data(message)
    if message_data.user_name in PPC_DEVS:
        return


    msg = service.process_message(message_data)

    say(text=msg, thread_ts=message["ts"])


def run():
    handler = SocketModeHandler(app, app_token=settings.SLACK_APP_TOKEN)
    handler.start()
