import logging
import gradio as gr

from src.adapters.llm import llm_client
from src.agents.classification import ClassificationAgent
from src.agents.exit_click import ExitClickAgent
from src.agents.offer_rank import OfferRankAgent
from src.agents.payment import PaymentAgent
from src.constants import UserInterface
from src.persistence.event_store import EventStore
from src.runtime.engine import Engine
from src.runtime.reducer import reducer

from src.schemas.interfaces import UserMessage


logger = logging.getLogger(__name__)

def run():
    def chat_function(message):
        logger.info(f"User query: {message}")

        engine = Engine(reducer=reducer,
                        event_store=EventStore())

        initial_state = {
            "request": message,
            "user_interface": "slack",
            "messages": [],
        }

        run_id, final_state = engine.run(
            initial_state=initial_state,
            agents=[
                ClassificationAgent(llm_client),
                OfferRankAgent(llm_client),
                PaymentAgent(llm_client),
                ExitClickAgent(llm_client),
            ],
        )
        logger.info(f"Chatbot response: {final_state}")
        return final_state

    logger.info("Launching Gradio Chat Interface...")
    ui = gr.ChatInterface(
        fn=chat_function,
        title="PPC-Data Chatbot",
        description="Ask questions about PPC-Data services: One Offer Rank, One Exit, Legacy Payments",
        theme="soft",
        submit_btn="Ask",
        type="messages",
    )
    ui.launch(server_name="0.0.0.0")
