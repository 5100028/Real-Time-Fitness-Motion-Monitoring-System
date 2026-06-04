"""
语音反馈模块 — 异步 TTS，支持 Windows SAPI
"""
import threading


class VoiceFeedback:
    def __init__(self, cooldown=2.5):
        self.cooldown = cooldown
        self.last_speak = 0
        self._engine = None
        self._init_engine()

    def _init_engine(self):
        try:
            import comtypes.client
            self._engine = comtypes.client.CreateObject("SAPI.SpVoice")
        except Exception:
            self._engine = None

    def say(self, text, timestamp=None):
        """异步播报文字，带冷却时间"""
        import time
        ts = timestamp or time.time()
        if ts - self.last_speak < self.cooldown:
            return
        self.last_speak = ts
        threading.Thread(target=self._speak, args=(text,), daemon=True).start()

    def _speak(self, text):
        try:
            if self._engine is not None:
                self._engine.Speak(text)
        except Exception:
            pass
