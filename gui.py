import sys
import os

from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QPushButton,
    QLabel,
    QVBoxLayout,
    QFileDialog,
    QProgressBar,
    QTextEdit,
    QFrame
)

from PySide6.QtCore import Qt, QThread, Signal

from services.audio_service import extract_audio
from services.transcribe_service import Transcriber
from services.translate_service import Translator
from services.subtitle_service import create_srt
from services.video_service import burn_subtitles


# ---------------------------
# Worker (обработка видео)
# ---------------------------

class Worker(QThread):

    progress = Signal(int)
    log = Signal(str)
    finished = Signal(str)

    def __init__(self, video_path, save_path):
        super().__init__()

        self.video_path = video_path
        self.save_path = save_path

    def run(self):

        self.log.emit("Извлечение аудио...")
        audio = extract_audio(self.video_path)

        self.progress.emit(20)

        self.log.emit("Распознавание речи...")

        transcriber = Transcriber()
        segments = transcriber.transcribe(audio)

        self.progress.emit(50)

        self.log.emit("Перевод...")

        translator = Translator()

        for seg in segments:
            seg["text"] = translator.translate(seg["text"])

        self.progress.emit(70)

        self.log.emit("Создание субтитров...")

        srt_file = "subtitles.srt"
        create_srt(segments, srt_file)

        self.progress.emit(85)

        self.log.emit("Вшивание субтитров в видео...")

        output = burn_subtitles(self.video_path, srt_file, self.save_path)

        self.progress.emit(100)

        self.finished.emit(output)


# ---------------------------
# Drag & Drop зона
# ---------------------------

class DropArea(QFrame):

    file_dropped = Signal(str)

    def __init__(self):

        super().__init__()

        self.setAcceptDrops(True)

        self.setStyleSheet("""
        QFrame{
            border: 2px dashed #777;
            border-radius: 10px;
            padding: 40px;
            background-color:#2b2b2b;
        }
        """)

        layout = QVBoxLayout()

        self.label = QLabel("Перетащите видео сюда")
        self.label.setAlignment(Qt.AlignCenter)

        layout.addWidget(self.label)

        self.setLayout(layout)

    def dragEnterEvent(self, event):

        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):

        file_path = event.mimeData().urls()[0].toLocalFile()

        if file_path.lower().endswith((".mp4", ".mkv", ".avi")):

            self.file_dropped.emit(file_path)


# ---------------------------
# Основное окно
# ---------------------------

class VideoSubtitleApp(QWidget):

    def __init__(self):

        super().__init__()

        self.video_path = None
        self.output_video = None

        self.setWindowTitle("AI Subtitle Generator")
        self.resize(500, 500)

        layout = QVBoxLayout()

        # Drop зона

        self.drop_area = DropArea()
        self.drop_area.file_dropped.connect(self.set_video)

        # кнопка выбора

        self.select_button = QPushButton("Выбрать видео")
        self.select_button.clicked.connect(self.select_video)

        # кнопка обработки

        self.generate_button = QPushButton("Создать субтитры")
        self.generate_button.setEnabled(False)
        self.generate_button.clicked.connect(self.start_processing)

        # прогресс

        self.progress = QProgressBar()

        # лог

        self.log = QTextEdit()
        self.log.setReadOnly(True)

        # кнопка запуска

        self.play_button = QPushButton("Открыть видео")
        self.play_button.setEnabled(False)
        self.play_button.clicked.connect(self.play_video)

        layout.addWidget(self.drop_area)
        layout.addWidget(self.select_button)
        layout.addWidget(self.generate_button)
        layout.addWidget(self.progress)
        layout.addWidget(self.log)
        layout.addWidget(self.play_button)

        self.setLayout(layout)

        self.apply_dark_theme()

    # ---------------------

    def apply_dark_theme(self):

        self.setStyleSheet("""

        QWidget{
            background-color:#1e1e1e;
            color:white;
            font-size:14px;
        }

        QPushButton{
            background-color:#3a3a3a;
            border:none;
            padding:10px;
            border-radius:6px;
        }

        QPushButton:hover{
            background-color:#505050;
        }

        QProgressBar{
            background:#2b2b2b;
            border-radius:5px;
            text-align:center;
        }

        QProgressBar::chunk{
            background:#4caf50;
        }

        QTextEdit{
            background:#2b2b2b;
            border-radius:6px;
        }

        """)

    # ---------------------

    def set_video(self, path):

        self.video_path = path

        self.drop_area.label.setText(os.path.basename(path))

        self.generate_button.setEnabled(True)

    # ---------------------

    def select_video(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите видео",
            "",
            "Video Files (*.mp4 *.mkv *.avi)"
        )

        if file_path:
            self.set_video(file_path)

    # ---------------------

    def start_processing(self):

        save_path, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить видео",
            "video_with_subs.mp4",
            "Video Files (*.mp4)"
        )

        if not save_path:
            return

        self.worker = Worker(self.video_path, save_path)

        self.worker.progress.connect(self.progress.setValue)
        self.worker.log.connect(self.add_log)
        self.worker.finished.connect(self.finished)

        self.worker.start()

    # ---------------------

    def add_log(self, text):

        self.log.append(text)

    # ---------------------

    def finished(self, output):

        self.output_video = output
        self.play_button.setEnabled(True)

        self.log.append("Видео готово!")

    # ---------------------

    def play_video(self):

        if self.output_video:
            os.startfile(self.output_video)


# ---------------------------

if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = VideoSubtitleApp()
    window.show()

    sys.exit(app.exec())