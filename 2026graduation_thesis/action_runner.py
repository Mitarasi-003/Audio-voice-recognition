#=============================================================================================
#動作を別スレッドで実行するためのコード
#
#actions.py の動作は time.sleep(2) を含み、そのまま呼ぶと音声認識のループが止まってしまう。
#ここで別スレッドに任せると、サーボの動作中も音声を聞き続けられ、サーボとステッピングモータを
#同時に動かせる。グループ ("servo", "stepper" など) ごとに、同時に1つだけ実行する。
#=============================================================================================

import threading


class ActionRunner:
    def __init__(self):
        self._threads = {}
        self._lock = threading.Lock()

    def is_busy(self, group):
        thread = self._threads.get(group)
        return thread is not None and thread.is_alive()

    def start(self, group, action, force=False):
        """
        group の動作として action を別スレッドで始める。
        そのグループが動作中なら始めない。ただし force=True (止まれなど) のときは必ず始める。
        始めたら True を返す。
        """
        with self._lock:
            if self.is_busy(group) and not force:
                print(f"{group} の動作中です。")
                return False

            thread = threading.Thread(target=self._run, args=(action,), daemon=True)
            self._threads[group] = thread
            thread.start()
            return True

    def start_all(self, jobs, force=False):
        """jobs = [(group, action), ...] を、ほぼ同時に始める"""
        return [self.start(group, action, force=force) for group, action in jobs]

    @staticmethod
    def _run(action):
        try:
            action()
        except Exception as error:
            print(f"動作エラー: {error}")
