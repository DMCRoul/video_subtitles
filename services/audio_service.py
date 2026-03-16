import subprocess

def extract_audio(video_path, audio_path="audio.wav"):

    cmd = [
        "ffmpeg",
        "-y",
        "-i", video_path,
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        "-c:a", "pcm_s16le",
        audio_path
    ]

    subprocess.run(cmd, check=True)

    return audio_path