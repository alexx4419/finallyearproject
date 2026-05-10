import pyttsx3


def text_to_speech(text):
    try:
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()

        return {"status": "spoken"}

    except Exception as e:
        return {"error": str(e)}


def speech_to_text_placeholder():
    """
    NOTE:
    Real speech-to-text is handled on frontend using:
    - react-speech-recognition OR Web Speech API

    Backend version requires:
    - Google Speech API OR Whisper
    """

    return {
        "message": "Use frontend speech recognition"
    }