if __name__ == "__main__":
    listener = Listener()

    while True:
        command = listener.listen()
        print("Command:", command)

        if "exit" in command:
            break