from utils.time_utils import format_time


def create_srt(segments, filename="subtitles.srt"):

    with open(filename, "w", encoding="utf-8") as f:

        for i, seg in enumerate(segments, 1):

            start = format_time(seg["start"])
            end = format_time(seg["end"])

            f.write(f"{i}\n")
            f.write(f"{start} --> {end}\n")
            f.write(seg["text"] + "\n\n")