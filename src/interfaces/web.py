import logging
import gradio as gr
from sqlalchemy import create_engine

from src.adapters.llm import llm_client
from src.agents.classification import ClassificationAgent
from src.agents.exit_click import ExitClickAgent
from src.agents.offer_rank import OfferRankAgent
from src.agents.payment import PaymentAgent
from src.agents.pre_parsing import PreParsingAgent
from src.config import settings
from src.persistence.event_store import EventStore
from src.runtime.engine import Engine
from src.runtime.reducer import reducer
from src.persistence.embed_store import embed_store
from src.tools.executors.offer_rank_snapshot import OfferRankSnapshotToolExecutor
from src.tools.executors.rag_query import RagQueryToolExecutor
from src.tools.tool_registry import ToolRegistry

logger = logging.getLogger(__name__)

def run():
    def chat_function(message, history):
        logger.info(f"User query: {message}")

        # Create OOR database engine (separate from event store)
        oor_engine = create_engine(settings.OOR_DB_DEV)

        tool_registry = ToolRegistry()
        tool_registry.set(OfferRankSnapshotToolExecutor(oor_engine=oor_engine))
        tool_registry.set(RagQueryToolExecutor(embed_store=embed_store))

        engine = Engine(reducer=reducer,
                        event_store=EventStore(),
                        embed_store=embed_store,
                        tool_registry=tool_registry)

        initial_state = {
            "user_request": message,
            "user_interface": "web",
            "messages": [],
            "next_agent": "PreParsingAgent"
        }

        run_id, final_state = engine.run(
            state=initial_state,
            agents=[
                PreParsingAgent(llm_client),
                ClassificationAgent(llm_client),
                OfferRankAgent(llm_client),
                PaymentAgent(llm_client),
                ExitClickAgent(llm_client),
            ],
        )
        logger.info(f"Chatbot response: {final_state}")

        return str(final_state)
        # # Extract assistant's message from state
        # messages = final_state.get("messages", [])
        # assistant_messages = [msg for msg in messages if msg.get("role") == "assistant"]
        #
        # if assistant_messages:
        #     response = assistant_messages[-1]["content"]
        # else:
        #     response = "I couldn't generate a response."
        #
        # return response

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
