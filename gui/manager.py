from gui.overlay import Overlay

overlay = Overlay()


def user(text):

    overlay.show_message(
        "👤  " + text
    )


def jarvis(text):

    overlay.show_message(
        "🤖  " + text
    )