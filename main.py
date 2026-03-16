from services.audio_service import extract_audio
from services.transcribe_service import Transcriber
from services.translate_service import Translator
from services.subtitle_service import create_srt
from services.video_service import burn_subtitles


def main():

    video_path = input("Введите путь к видео: ")

    print("Извлечение аудио...")

    audio = extract_audio(video_path)

    print("Распознавание речи...")

    transcriber = Transcriber()
    segments = transcriber.transcribe(audio)

    print("Перевод...")

    translator = Translator()

    for seg in segments:
        seg["text"] = translator.translate(seg["text"])

    print("Создание субтитров...")

    srt_file = "subtitles.srt"
    create_srt(segments, srt_file)

    print("Субтитры созданы:", srt_file)

    print("Вшивание субтитров в видео...")

    output_video = burn_subtitles(video_path, srt_file)

    print("Готово!")
    print("Видео с субтитрами:", output_video)


if __name__ == "__main__":
    main()