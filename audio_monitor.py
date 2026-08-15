import sounddevice as sd
import numpy as np


class AudioMonitor:

    def __init__(self):
        self.level = 0

        self.stream = sd.InputStream(
            channels=1,
            callback=self.callback
        )

        self.stream.start()

    def callback(self, indata, frames, time, status):

        volume = np.linalg.norm(indata) * 10

        self.level = min(volume, 1.0)

    def get_level(self):

        return self.level