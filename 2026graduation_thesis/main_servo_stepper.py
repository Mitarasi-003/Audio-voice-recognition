# main_servo_stepper.py
#
# 音声コマンド「上」「下」でステッピングモータを3秒間動かす

import json
import sounddevice as sd

from voice_vocab import create_recognizer
from action_runner import ActionRunner
from stepper_controller import StepperController

from response_time import ResponseTimer
from logger import save_response_time


def build_commands(runner, stepper):
    """音声コマンドと動作の対応"""

    return {
        "上": lambda: runner.start(
            "stepper", lambda: stepper.forward_for(3)
        ),
        "下": lambda: runner.start(
            "stepper", lambda: stepper.backward_for(3)
        ),
    }


def main():
    stepper = None

    try:
        stepper = StepperController()
        runner = ActionRunner()

        COMMANDS = build_commands(runner, stepper)
        recognizer = create_recognizer(COMMANDS.keys())
        timer = ResponseTimer()

        print("「上」または「下」と話しかけてください（Ctrl+Cで終了）")
        print("モータは各コマンドで3秒間動作して自動停止します。")
        print("応答時間を response_times.csv に保存します。")

        with sd.RawInputStream(
            samplerate=16000,
            blocksize=4000,
            dtype="int16",
            channels=1,
        ) as stream:

            while True:
                data, overflowed = stream.read(4000)
                data = bytes(data)

                if recognizer.AcceptWaveform(data):
                    result = json.loads(recognizer.Result())
                    recognized_text = result["text"]

                    if not recognized_text:
                        continue

                    print("認識結果:", recognized_text)
                    timer.start()

                    action = COMMANDS.get(recognized_text)

                    if action is None:
                        timer.finish()
                        print("登録されていないコマンドです。")
                        continue

                    response_time_ms = timer.finish()
                    print(f"応答時間: {response_time_ms:.2f} ms")

                    save_response_time(recognized_text, response_time_ms)
                    action()

    except KeyboardInterrupt:
        print("\n終了しました。")

    finally:
        if stepper is not None:
            try:
                stepper.close()
            except Exception as error:
                print(f"ステッピングモータ終了処理エラー: {error}")


if __name__ == "__main__":
    main()
