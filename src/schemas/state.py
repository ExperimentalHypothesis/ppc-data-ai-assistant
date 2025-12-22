from src.cruds.message_crud import MessageCRUD


class State:
    def __init__(self, crud: MessageCRUD):
        self.messages = []
        self.crud = crud

    def apply(self, modifier: StateModifier):
        modifier.




class StateModifier:
    def update_db(self, crud):
        pass

    def update_memory(self, memory: list):
        pass




class AddMessage(StateModifier):
    def __init__(self, messages):
        self.messages = messages

    def update_db(self, crud):
        crud.save_message(self.messages)

    def update_memory(self, memory: list):
        self

