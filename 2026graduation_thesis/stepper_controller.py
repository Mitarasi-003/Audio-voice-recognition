#=============================================================================================
#ステッピングモータ (Pololu Tic T500) を音声コマンドで動かすためのコード
#DCMotorController と同じ形 (forward / backward / stop / close) にしてある
#
#連続回転 (速度制御) で動かす。stop() は MAX_DECEL に従って減速して止まる。
#動かす前に毎回 Safe Start を解除する (Pololu の Linux 用サンプルと同じ手順)。
#=============================================================================================

import time

from tic_controller import TicController
from tic_config import STEPPER_SPEED, MAX_DECEL


class StepperController:
    def __init__(self, tic=None):
        self.tic = tic if tic is not None else TicController()

        #音声で動かすときの速度 [マイクロステップ / 10,000 秒]
        self.speed = STEPPER_SPEED
        self.direction = 0

        #スケッチの setup() と同じ初期化 (電流制限、ステップ設定、励磁、Safe Start 解除など)
        self.tic.setup()

        #通信タイムアウト防止 (メインの音声認識とは別のスレッドで送り続ける)
        self.tic.start_keepalive()

    def _run(self, direction):
        self.tic.exit_safe_start()
        self.tic.set_target_velocity(direction * self.speed)
        self.direction = direction

    def forward(self):
        self._run(+1)
        print("ステッピングモータ: 正転")

    def backward(self):
        self._run(-1)
        print("ステッピングモータ: 逆転")

    def forward_for(self, seconds=3):
        """指定秒数だけ正転し、その後停止する"""
        self.forward()
        try:
            time.sleep(seconds)
        finally:
            self.stop()

    def backward_for(self, seconds=3):
        """指定秒数だけ逆転し、その後停止する"""
        self.backward()
        try:
            time.sleep(seconds)
        finally:
            self.stop()

    def stop(self):
        self.tic.set_target_velocity(0)
        self.direction = 0
        print("ステッピングモータ: 停止")

    def close(self):
        """減速して止まるのを待ってから、励磁を止めて通信を終了する"""
        self.stop()

        #停止までの時間 = 速度 / 減速度 (速度は 1/10,000 秒、減速度は 1/100 秒² の単位)
        time.sleep(self.speed / (MAX_DECEL * 100) + 0.1)

        self.tic.close()
