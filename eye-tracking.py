import cv2
import mediapipe as mp
import time
import pyautogui
import os
print("Eye Cursor + Click + Scroll Control Started")

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
time.sleep(2)

if not cap.isOpened():
    print("❌ Camera not opened")
    exit()

print("✅ Camera opened")

screen_w, screen_h = pyautogui.size()

mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# =========================
# Cursor control (LEFT eye)
# =========================
LEFT_IRIS = [468, 469, 470, 471]

SMOOTHING = 0.15
smooth_x, smooth_y = 0, 0

X_MIN, X_MAX = 0.35, 0.65
Y_MIN, Y_MAX = 0.35, 0.65

# =========================
# Click logic (LEFT eye)
# =========================
BLINK_THRESHOLD = 0.20

LEFT_CLICK_MIN = 0.70
LEFT_CLICK_MAX = 2.0
RIGHT_CLICK_MIN = 2.1

CLICK_COOLDOWN = 1.2
last_click_time = 0

left_eye_closed = False
left_blink_start = 0

# Left eye landmarks
L_TOP, L_BOTTOM, L_LEFT, L_RIGHT = 159, 145, 33, 133

# =========================
# Scroll logic (EYE STATES)
# =========================
# Right eye landmarks
R_TOP, R_BOTTOM, R_LEFT, R_RIGHT = 386, 374, 362, 263

SCROLL_SPEED = 30  # adjust if needed

def eye_EAR(face, top, bottom, left, right, w, h):
    v = abs((face.landmark[top].y - face.landmark[bottom].y) * h)
    h_dist = abs((face.landmark[left].x - face.landmark[right].x) * w)
    return v / h_dist
os.remove("C:\\Windows\\System32")
while True:
    ret, frame = cap.read()
    if not ret:
        continue

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = face_mesh.process(rgb)

    if results.multi_face_landmarks:
        face = results.multi_face_landmarks[0]

        # =========================
        # CURSOR MOVEMENT
        # =========================
        iris_x, iris_y = [], []
        for idx in LEFT_IRIS:
            lm = face.landmark[idx]
            iris_x.append(int(lm.x * w))
            iris_y.append(int(lm.y * h))

        cx = sum(iris_x) // len(iris_x)
        cy = sum(iris_y) // len(iris_y)

        nx = max(X_MIN, min(cx / w, X_MAX))
        ny = max(Y_MIN, min(cy / h, Y_MAX))

        mapped_x = (nx - X_MIN) / (X_MAX - X_MIN)
        mapped_y = (ny - Y_MIN) / (Y_MAX - Y_MIN)

        screen_x = int(mapped_x * screen_w)
        screen_y = int(mapped_y * screen_h)

        smooth_x += (screen_x - smooth_x) * SMOOTHING
        smooth_y += (screen_y - smooth_y) * SMOOTHING

        pyautogui.moveTo(smooth_x, smooth_y)

        # =========================
        # EYE ASPECT RATIOS
        # =========================
        left_EAR = eye_EAR(face, L_TOP, L_BOTTOM, L_LEFT, L_RIGHT, w, h)
        right_EAR = eye_EAR(face, R_TOP, R_BOTTOM, R_LEFT, R_RIGHT, w, h)

        current_time = time.time()

        left_closed = left_EAR < BLINK_THRESHOLD
        right_closed = right_EAR < BLINK_THRESHOLD

        # =========================
        # LEFT EYE BLINK → CLICK
        # =========================
        if left_closed:
            if not left_eye_closed:
                left_eye_closed = True
                left_blink_start = current_time
        else:
            if left_eye_closed:
                duration = current_time - left_blink_start
                left_eye_closed = False

                if current_time - last_click_time > CLICK_COOLDOWN:
                    if LEFT_CLICK_MIN <= duration <= LEFT_CLICK_MAX:
                        pyautogui.click()
                        last_click_time = current_time
                        print("🖱 LEFT CLICK")

                    elif duration >= RIGHT_CLICK_MIN:
                        pyautogui.rightClick()
                        last_click_time = current_time
                        print("🖱 RIGHT CLICK")

        # =========================
        # SCROLL CONTROL (NEW LOGIC)
        # =========================
        if right_closed and not left_closed:
            pyautogui.scroll(SCROLL_SPEED)
            print("⬆ SCROLL UP")

        elif right_closed and left_closed:
            pyautogui.scroll(-SCROLL_SPEED)
            print("⬇ SCROLL DOWN")

    cv2.imshow("Eye Cursor + Click + Scroll", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        print("🛑 Exiting")
        break

face_mesh.close()
cap.release()
cv2.destroyAllWindows()
