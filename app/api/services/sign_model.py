import os


def predict(frames, fps):
    return os.getenv("SIGN_STUB_WORD", "INTERNET"), 0.93