#=============================================================================================
#コマンドの言葉から音声認識器を作るためのコード
#モデルの読み込みは voice.py のものをそのまま使う (voice.py は書き換えない)
#語彙を COMMANDS の言葉から作るので、コマンドを足しても語彙の書き忘れが起きない
#=============================================================================================

import json

from vosk import KaldiRecognizer

from voice import model


def create_recognizer(words):
    vocabulary = json.dumps(list(words), ensure_ascii=False)

    return KaldiRecognizer(
        model,
        16000,
        vocabulary,
    )
