# print("0")
# import logging
# import gradio as gr
# from src.constants import UserInterface
# from src.schemas.interfaces import UserMessage
#
# from src.services.message_service import MessageService
#
# logger = logging.getLogger(__name__)
#
# def run():
#     def chat_function(message, history):
#         logger.info(f"User query: {message}")
#         response = service.process_message(UserMessage(message=message))
#         logger.info(f"Chatbot response: {response}")
#         return response
#
#     logger.info("Launching Gradio Chat Interface...")
#     ui = gr.ChatInterface(
#         fn=chat_function,
#         title="PPC-Data Chatbot",
#         description="Ask questions about PPC-Data services: One Offer Rank, One Exit, Legacy Payments",
#         theme="soft",
#         submit_btn="Ask",
#         type="messages",
#     )
#     ui.launch(server_name="0.0.0.0")
