import os
import time

try:
    import torch
    if hasattr(os, "add_dll_directory"):
        torch_lib_path = os.path.join(os.path.dirname(torch.__file__), "lib")
        if os.path.exists(torch_lib_path):
            os.add_dll_directory(torch_lib_path)
except Exception:
    pass

import sounddevice as sd
import soundfile as sf
import numpy as np

from faster_whisper import WhisperModel


class Listener:

    def __init__(self):

        self.running = True

        self.model = None

        # Audio settings
        self.sample_rate = 16000

        # Small chunks used to detect speech
        self.chunk_duration = 0.25

        # Minimum volume considered as speech
        self.voice_threshold = 0.015

        # How long silence must continue before recording stops
        self.silence_duration = 0.9

        # Maximum length of one command
        self.max_recording_time = 10

    # ==========================================
    # LOAD WHISPER
    # ==========================================

    def load_model(self):
        if self.model is None:
            start = time.time()

            print("Loading Faster Whisper model...")

            self.model = WhisperModel(
                "small",
                device="cpu",
                compute_type="int8"
            )

            print(
                f"Faster Whisper loaded successfully "
                f"in {time.time() - start:.2f} seconds."
            )

    # ==========================================
    # STOP
    # ==========================================

    def stop(self):

        self.running = False

        try:
            sd.stop()
        except Exception:
            pass

    # ==========================================
    # CHECK VOLUME
    # ==========================================

    def is_voice(self, audio):

        if len(audio) == 0:
            return False

        volume = np.sqrt(
            np.mean(
                np.square(audio)
            )
        )

        return volume > self.voice_threshold

    # ==========================================
    # LISTEN FOR COMPLETE SENTENCE
    # ==========================================

    def listen(self):

        if not self.running:
            return ""

        self.load_model()

        print("Listening...")

        chunk_size = int(
            self.sample_rate * self.chunk_duration
        )

        audio_chunks = []

        speech_started = False

        silence_start = None

        recording_start = time.time()

        # --------------------------------------
        # Open microphone stream
        # --------------------------------------

        try:

            with sd.InputStream(
                samplerate=self.sample_rate,
                channels=1,
                dtype="float32",
                blocksize=chunk_size
            ) as stream:

                self._mic_error_count = 0

                while self.running:

                    # Read a small piece of audio
                    audio, overflowed = stream.read(
                        chunk_size
                    )

                    audio = np.squeeze(audio)

                    # ------------------------------
                    # Detect voice
                    # ------------------------------

                    voice_detected = self.is_voice(audio)

                    # ------------------------------
                    # Voice started
                    # ------------------------------

                    if voice_detected:

                        if not speech_started:

                            speech_started = True

                            print("Voice detected...")

                        audio_chunks.append(
                            audio.copy()
                        )

                        silence_start = None

                    # ------------------------------
                    # Silence
                    # ------------------------------

                    else:

                        if speech_started:

                            # Keep a little silence at the end
                            # so Whisper gets the complete word.
                            audio_chunks.append(
                                audio.copy()
                            )

                            if silence_start is None:

                                silence_start = time.time()

                            elif (
                                time.time() - silence_start
                                >= self.silence_duration
                            ):

                                print(
                                    "Speech finished."
                                )

                                break

                    # ------------------------------
                    # Maximum recording time
                    # ------------------------------

                    if (
                        time.time() - recording_start
                        >= self.max_recording_time
                    ):

                        if speech_started:

                            print(
                                "Maximum recording time reached."
                            )

                        break

        except Exception as e:

            self._mic_error_count = getattr(self, "_mic_error_count", 0) + 1
            backoff = min(1.0 * (1.5 ** (self._mic_error_count - 1)), 5.0)
            print(
                f"[Listener] Microphone Error (attempt {self._mic_error_count}): {e}"
            )
            time.sleep(backoff)

            return ""

        # ==========================================
        # NO SPEECH
        # ==========================================

        if not audio_chunks:

            return ""

        if not speech_started:

            return ""

        # ==========================================
        # COMBINE AUDIO
        # ==========================================

        audio_data = np.concatenate(
            audio_chunks
        )

        # ==========================================
        # SAVE TEMPORARY AUDIO
        # ==========================================

        audio_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
        os.makedirs(audio_dir, exist_ok=True)
        wav_file = os.path.join(audio_dir, "voice.wav")

        try:

            sf.write(
                wav_file,
                audio_data,
                self.sample_rate
            )

        except Exception as e:

            print(
                "Audio Save Error:",
                e
            )

            return ""

        # ==========================================
        # WHISPER
        # ==========================================

        transcribe_start = time.time()

        print("Transcribing...")

        try:

            segments, info = self.model.transcribe(

                wav_file,

                language="en",

                beam_size=1,

                vad_filter=True,

                condition_on_previous_text=False

            )

            text = ""

            for segment in segments:

                text += segment.text
                print(
    f"Transcription completed in "
    f"{time.time() - transcribe_start:.2f} seconds."
)

        except Exception as e:

            print(
                "Whisper Error:",
                e
            )

            return ""

        # ==========================================
        # CLEAN TEXT
        # ==========================================

        text = (
            text
            .strip()
            .lower()
            .replace(".", "")
            .replace(",", "")
            .replace("!", "")
            .replace("?", "")
        )

        if text:

            print(
                "You:",
                text
            )

        return text