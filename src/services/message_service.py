from src.config import settings
from src.depedencies import llm_client
from src.schemas.database import UserRequestCreateSchema, RequestClassificationCreateSchema
from src.schemas.interfaces import UserMessage
from src.agents.request_classification import ClassificationAgent
from src.cruds.message_crud import MessageCRUD
from src.constants import Domain, UserInterface, UserRequestStatus
from src.setup_logging import logger


class MessageService:
    def __init__(
        self,
        user_interface: UserInterface,
    ):
        """
        Thin service layers connecting user interfaces with agents
        """
        self.user_interface = user_interface
        self.message_crud = MessageCRUD() # TODO dep inj
        self.classification_agent = ClassificationAgent(client=llm_client) # TODO dep inj

    def process_message(self, user_message: UserMessage) -> str:
        """Core business logic for processing incoming messages."""

        # Step 1: Save the raw request first (can't fail due to classification issues)
        raw_request = UserRequestCreateSchema(
            user_interface=self.user_interface,
            user_name=user_message.user_name,
            message=user_message.message,
            status=UserRequestStatus.PROCESSING
        )
        request_id = self.message_crud.save_raw_request(raw_request)

        try:
            # Step 2: Classify the request and save the classification
            classification = self.classification_agent.solve(user_message.message)
            classification_data = RequestClassificationCreateSchema(
                user_request_id=request_id,
                model=settings.LLM_MODEL,
                domain=classification.domain,
                reasoning=classification.reasoning,
                confidence=classification.confidence,
                severity=classification.severity,
            )
            classification_id = self.message_crud.save_classification(classification_data)

            # Step 3: Update request status to completed
            self.message_crud.update_request_status(request_id, UserRequestStatus.COMPLETED)

            logger.info(f"Successfully processed request {request_id} with classification {classification_id}")
            return str(classification_data)

        except Exception as e:
            self.message_crud.update_request_status(request_id, UserRequestStatus.FAILED)
            return f"Sorry, I encountered an error processing your request: {str(e)}"

