from listener import Listener


listener = Listener()


print("Jarvis voice test started")


while True:

    command = listener.listen()


    if command:

        print("Detected command:", command)


    if "exit" in command or "thank you" in command or "thanks" in command:

        print("Jarvis shutting down")

        break