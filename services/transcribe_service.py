from faster_whisper import WhisperModel

class Transcriber:

    def __init__(self):

        self.model = WhisperModel(
            "medium",
            device="cpu",
            compute_type="int8"
        )

    def transcribe(self, audio_file):

        segments, info = self.model.transcribe(
            audio_file,
            beam_size=5
        )

        result = []

        for seg in segments:

            result.append({
                "start": seg.start,
                "end": seg.end,
                "text": seg.text.strip()
            })

        return result