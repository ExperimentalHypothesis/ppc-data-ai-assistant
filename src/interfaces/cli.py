import logging
from sqlalchemy import create_engine

from src.adapters.llm import llm_client
from src.agents.classification import ClassificationAgent
from src.agents.exit_click import ExitClickAgent
from src.agents.offer_rank import OfferRankAgent
from src.agents.payment import PaymentAgent
from src.agents.pre_parsing import PreParsingAgent
from src.config import settings
from src.persistence.event_store import EventStore
from src.persistence.embed_store import embed_store
from src.runtime.engine import Engine
from src.runtime.reducer import reducer
from src.tools.executors.offer_rank_snapshot import OfferRankSnapshotToolExecutor
from src.tools.executors.rag_query import RagQueryToolExecutor
from src.tools.tool_registry import ToolRegistry

logger = logging.getLogger(__name__)


def run():
    """
    Run interactive CLI for testing the AI assistant.
    """
    print("=" * 60)
    print("PPC On-call Assistant - CLI Interface")
    print("=" * 60)
    print("Type your message and press Enter.")
    print("Type 'exit' or 'quit' to exit.\n")

    while True:
        try:
            # Get user input
            user_message = input("\nYou: ").strip()

            if not user_message:
                continue

            if user_message.lower() in ["exit", "quit", "q"]:
                print("\nGoodbye!")
                break

            # Create OOR database engine (separate from event store)
            oor_engine = create_engine(settings.OOR_DB_DEV)

            # Set up tool registry
            tool_registry = ToolRegistry()
            tool_registry.set(OfferRankSnapshotToolExecutor(oor_engine=oor_engine))
            tool_registry.set(RagQueryToolExecutor(embed_store=embed_store))

            # Create engine
            engine = Engine(
                reducer=reducer,
                event_store=EventStore(),
                embed_store=embed_store,
                tool_registry=tool_registry
            )

            # Set up initial state
            initial_state = {
                "user_request": user_message,
                "user_name": "CLI User",
                "user_interface": "cli",
                "messages": [],
                "next_agent": "PreParsingAgent"
            }

            # Run the engine
            print("\nAssistant: Processing...\n")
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

            # Extract and display assistant's response
            messages = final_state.get("messages", [])
            assistant_messages = [msg for msg in messages if msg.get("role") == "assistant"]

            if assistant_messages:
                response = assistant_messages[-1]["content"]
                print(f"Assistant: {response}")
            else:
                print(f"Assistant: {final_state}")

            print(f"\n[Run ID: {run_id}]")

        except KeyboardInterrupt:
            print("\n\nInterrupted by user. Goodbye!")
            break
        except Exception as e:
            logger.exception("Error processing request")
            print(f"\nError: {str(e)}")
            print("Please try again or type 'exit' to quit.")
