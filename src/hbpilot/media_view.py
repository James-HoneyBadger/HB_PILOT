"""A 320 by 200 PILOT display and short, local sine tones."""
import io
import math
import wave
from array import array


def paint(canvas, commands):
    state = canvas.root_state
    state.drawing_actions.clear()
    color = "black"
    for op, *args in commands:
        if op == "COLOR":
            color = args[0].lower()
            continue
        style = canvas.fill(fill_style=color) if op.startswith("FILL") else canvas.stroke(stroke_style=color, line_width=2)
        with style:
            if op == "LINE":
                canvas.move_to(*args[:2])
                canvas.line_to(*args[2:])
            elif op.endswith("RECT"):
                canvas.rect(*args)
            else:
                canvas.arc(*args)
    canvas.redraw()


def tone_bytes(hz, ms):
    rate = 24000
    count = rate * ms // 1000
    step = math.tau * hz / rate
    samples = array("h", (round(6000 * math.sin(step*i) * min(1, i/120, (count-1-i)/120))
                          for i in range(count)))
    buf = io.BytesIO()
    with wave.open(buf, "wb") as sound:
        sound.setparams((1, 2, rate, count, "NONE", ""))
        sound.writeframes(samples.tobytes())
    return buf.getvalue()


def play_tone(hz, ms):
    from ctypes import CDLL
    from rubicon.objc import ObjCClass
    CDLL("/System/Library/Frameworks/AVFoundation.framework/AVFoundation")
    data = tone_bytes(hz, ms)
    audio = ObjCClass("NSData").dataWithBytes(data, length=len(data))
    player = ObjCClass("AVAudioPlayer").alloc().initWithData(audio, error=None)
    if not player or not player.play():
        raise RuntimeError("Audio playback unavailable")
    return player
