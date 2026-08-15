import asyncio
import edge_tts
import pygame
import os

class Speaker:

    def __init__(self):

        self.voice = "en-US-GuyNeural"

        self.initialized = False

    def initialize(self):

        if not self.initialized:

            pygame.mixer.init()

            self.initialized = True

    async def _speak(self, text):

        self.initialize()

        communicate = edge_tts.Communicate(
            text,
            self.voice
        )

        audio_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
        os.makedirs(audio_dir, exist_ok=True)
        audio_file = os.path.join(audio_dir, "voice.mp3")

        await communicate.save(audio_file)

        pygame.mixer.music.load(audio_file)

        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():

            await asyncio.sleep(0.05)

        pygame.mixer.music.unload()

        if os.path.exists(audio_file):

            os.remove(audio_file)

    def speak(self, text):

        print("Jarvis:", text)

        asyncio.run(self._speak(text))