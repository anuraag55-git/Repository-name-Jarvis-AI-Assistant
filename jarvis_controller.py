from commands import execute


class JarvisController:

    def __init__(self):
        self.state = "sleeping"
        self.last_command = None

    def process(self, command):

        command = command.strip().lower()

        if not command:
            return None

        # Waiting for wake word
        if self.state == "sleeping":

            if "jarvis" in command:

                self.state = "listening"

                return "Yes?"

            return None


        # Waiting for actual command
        elif self.state == "listening":

            response = execute(command)

            self.state = "sleeping"

            return response