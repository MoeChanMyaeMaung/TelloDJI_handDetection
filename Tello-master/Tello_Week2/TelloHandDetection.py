from djitellopy import Tello
import cv2
import mediapipe as mp

# Initialize Tello
tello = Tello()
tello.connect()
print(f"Battery: {tello.get_battery()}%")
tello.takeoff()


tello.streamon()
frame_read = tello.get_frame_read()

# Mediapipe setup
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

# Frame size
FRAME_W, FRAME_H = 640, 480
MOVE_DIST = 40  # cm

# Fingertips for Index, Middle, Ring, Pinky
FINGERS_TIPS = [8, 12, 16, 20]

def count_fingers_no_thumb(hand_landmarks):
    """Count raised fingers (ignore thumb)"""
    fingers = []
    for tip_id in FINGERS_TIPS:
        # Compare fingertip Y with PIP joint (tip-2)
        if hand_landmarks.landmark[tip_id].y < hand_landmarks.landmark[tip_id - 2].y:
            fingers.append(1)
        else:
            fingers.append(0)
    return sum(fingers)

while True:
    frame = frame_read.frame
    frame = cv2.resize(frame, (FRAME_W, FRAME_H))
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Count fingers (ignore thumb)
            finger_count = count_fingers_no_thumb(hand_landmarks)

            cv2.putText(frame, f"Fingers: {finger_count}", (10, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            # Drone movement
            if finger_count == 1:
                print("Move UP")
                tello.move_up(MOVE_DIST)
            elif finger_count == 2:
                print("Move DOWN")
                tello.move_down(MOVE_DIST)
            elif finger_count == 3:
                print("Move FORWARD")
                tello.move_forward(MOVE_DIST)
            elif finger_count == 4:
                print("Move BACKWARD")
                tello.move_back(MOVE_DIST)

    cv2.imshow("Tello Hand Detection", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        tello.land()
        break

tello.streamoff()
cv2.destroyAllWindows()
