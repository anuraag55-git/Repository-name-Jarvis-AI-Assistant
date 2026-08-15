class ConversationManager:

    def __init__(self):

        self.history = []

        self.max_history = 12

    def add_user(self, message):

        self.history.append({
            "role": "user",
            "content": message
        })

        self.trim()

    def add_assistant(self, message):

        self.history.append({
            "role": "assistant",
            "content": message
        })

        self.trim()

    def get_messages(self):

        messages = [

            {
                "role": "system",
                "content":
                (
                    "You are Jarvis, an intelligent AI assistant inspired by Iron Man."
                    " Speak naturally."
                    " Keep answers concise unless the user asks for detail."
                    " Remember the ongoing conversation."
                    " If the user asks follow-up questions like 'why', 'how',"
                    " 'give an example', 'explain more', answer using previous context."
                    " Never say you are ChatGPT."
                    " Address the user as Anuraag only occasionally."
                )
            }

        ]

        messages.extend(self.history)

        return messages

    def clear(self):

        self.history = []

    def trim(self):

        if len(self.history) > self.max_history:

            self.history = self.history[-self.max_history:]