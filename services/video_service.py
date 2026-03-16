import subprocess

def burn_subtitles(video_path, srt_path, output="video_with_subs.mp4"):

    cmd = [
        "ffmpeg",
        "-y",
        "-i", video_path,
        "-vf", f"subtitles={srt_path}",
        output
    ]

    subprocess.run(cmd, check=True)

    return output