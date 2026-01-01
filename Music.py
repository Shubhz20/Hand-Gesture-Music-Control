import cv2
import mediapipe as mp
import subprocess

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

def run(script):
    subprocess.run(["osascript", "-e", script])

def app_running(name):
    r = subprocess.run(
        ["osascript", "-e", f'tell application \"System Events\" to (name of processes) contains \"{name}\"'],
        capture_output=True)
    return "true" in r.stdout.decode().lower()

def yt_keypress(key, with_shift=False):
    if with_shift:
        ks = f'keystroke "{key}" using shift down'
    else:
        ks = f'keystroke "{key}"'

    script =   (ks, ks)

    run(script)


def yt_playpause(): yt_keypress("k")
def yt_next():      yt_keypress("n", with_shift=True)
def yt_prev():      yt_keypress("p", with_shift=True)


def playpause():
    if app_running("Music"):   run('tell application "Music" to playpause')
    if app_running("Spotify"): run('tell application "Spotify" to playpause')
    yt_playpause()

def next_track():
    if app_running("Music"):   run('tell application "Music" to next track')
    if app_running("Spotify"): run('tell application "Spotify" to next track')
    yt_next()

def prev_track():
    if app_running("Music"):   run('tell application "Music" to previous track')
    if app_running("Spotify"): run('tell application "Spotify" to previous track')
    yt_prev()

cap = cv2.VideoCapture(0)

with mp_hands.Hands(
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5) as hands:

    while True:
        ok, frame = cap.read()
        if not ok: continue

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)

        fingerCount = 0

        if result.multi_hand_landmarks:
            hand = result.multi_hand_landmarks[0]
            lm = hand.landmark

            if lm[8].y < lm[6].y: fingerCount += 1
            if lm[12].y < lm[10].y: fingerCount += 1
            if lm[16].y < lm[14].y: fingerCount += 1
            if lm[20].y < lm[18].y: fingerCount += 1

            mp_drawing.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)

        # gestures
        if fingerCount == 1:
            next_track()
        elif fingerCount == 2:
            prev_track()
        elif fingerCount == 4:
            playpause()

        cv2.putText(frame, str(fingerCount), (40, 430),
                    cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 3)

        cv2.imshow("Music Control", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

cap.release()
cv2.destroyAllWindows()