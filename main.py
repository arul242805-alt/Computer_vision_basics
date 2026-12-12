import cv2
import mediapipe as mp
import pyautogui
import math
import time
import config

# Disable PyAutoGUI failsafe
pyautogui.FAILSAFE = False

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

def get_distance(p1, p2):
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])

def main():
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FPS, 60) 
    
    hands = mp_hands.Hands(
        min_detection_confidence=0.85,
        min_tracking_confidence=0.85,
        max_num_hands=1 
    )

    if not cap.isOpened():
        print("[ERROR] Cannot open webcam.")
        return

    screen_w, screen_h = pyautogui.size()
    print("\n[INFO] Max Speed Controller Running...")
    print(" -> Move Cursor: Open Hand (Palm facing camera)")
    print(" -> Left Click: Pinch (Index + Thumb)")
    print(" -> Right Click: Show ONLY Pinky finger")
    print(" -> Task View: 2 Fingers (Peace Sign)")
    print(" -> Volume Up: Show BACK of Hand")
    print(" -> Press 'q' to quit.\n")

    left_click_locked = False
    last_action_time = 0
    prev_x, prev_y = 0, 0

    while True:
        ret, frame = cap.read()
        if not ret: break
        frame = cv2.flip(frame, 1)
        h, w, c = frame.shape
        
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        current_time = time.time()
        action_text = "Ready"
        text_color = (255, 255, 255) # White

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                idx_tip = hand_landmarks.landmark[8]
                thumb_tip = hand_landmarks.landmark[4]
                pinky_tip = hand_landmarks.landmark[20]
                
                palm_center = hand_landmarks.landmark[9]

                idx_x, idx_y = int(idx_tip.x * w), int(idx_tip.y * h)
                thumb_x, thumb_y = int(thumb_tip.x * w), int(thumb_tip.y * h)
                pinky_x, pinky_y = int(pinky_tip.x * w), int(pinky_tip.y * h)

                # --- FINGER COUNTING ---
                fingers_up = 0
                if hand_landmarks.landmark[8].y < hand_landmarks.landmark[6].y: fingers_up += 1
                if hand_landmarks.landmark[12].y < hand_landmarks.landmark[10].y: fingers_up += 1
                if hand_landmarks.landmark[16].y < hand_landmarks.landmark[14].y: fingers_up += 1
                if hand_landmarks.landmark[20].y < hand_landmarks.landmark[18].y: fingers_up += 1

                dist_index_thumb = get_distance((idx_x, idx_y), (thumb_x, thumb_y))
                
                # ==========================================
                # 1. VOLUME UP (Back of Hand Detection)
                # ==========================================
                # When the back of the hand is shown, the pinky tip drops lower than the thumb tip,
                # AND the horizontal distance between thumb and pinky shrinks (thumb curls inward).
                is_back_of_hand = (pinky_tip.y > thumb_tip.y) and (abs(pinky_x - thumb_x) < 80)

                if is_back_of_hand and fingers_up >= 4:
                    if current_time - last_action_time > 0.5: # Slightly faster cooldown for volume
                        pyautogui.press("volumeup")
                        action_text = "VOLUME UP (Back Hand)"
                        text_color = (0, 165, 255) # Orange
                        last_action_time = current_time
                        left_click_locked = False
                        
                # ==========================================
                # 2. TASK VIEW (2 Fingers)
                # ==========================================
                elif fingers_up == 2 and hand_landmarks.landmark[16].y > hand_landmarks.landmark[14].y: 
                    if current_time - last_action_time > 1.2:
                        pyautogui.hotkey("win", "tab")
                        action_text = "TASK VIEW OPENED"
                        text_color = (0, 255, 255) # Yellow
                        last_action_time = current_time
                        left_click_locked = False

                # ==========================================
                # 3. RIGHT CLICK (Only Pinky up)
                # ==========================================
                elif fingers_up == 1 and hand_landmarks.landmark[20].y < hand_landmarks.landmark[18].y:
                    if hand_landmarks.landmark[8].y > hand_landmarks.landmark[6].y:
                        if not left_click_locked:
                            pyautogui.rightClick()
                            action_text = "RIGHT CLICK"
                            text_color = (0, 0, 255) # Red
                            left_click_locked = True
                        cv2.circle(frame, (pinky_x, pinky_y), 20, (0, 0, 255), 3)

                # ==========================================
                # 4. SINGLE LEFT CLICK (Index + Thumb Pinch)
                # ==========================================
                elif dist_index_thumb < config.CLICK_DISTANCE_THRESHOLD:
                    if not left_click_locked:
                        pyautogui.click()
                        action_text = "SINGLE LEFT CLICK"
                        text_color = (0, 255, 0) # Green
                        left_click_locked = True
                    cv2.circle(frame, (idx_x, idx_y), 20, (0, 255, 0), 3)

                # ==========================================
                # 5. CURSOR MOVEMENT (Open Hand)
                # ==========================================
                else:
                    left_click_locked = False
                    
                    screen_x = int(palm_center.x * screen_w)
                    screen_y = int(palm_center.y * screen_h)
                    
                    curr_x = prev_x + (screen_x - prev_x) / config.MOUSE_SMOOTHING
                    curr_y = prev_y + (screen_y - prev_y) / config.MOUSE_SMOOTHING
                    
                    pyautogui.moveTo(curr_x, curr_y)
                    prev_x, prev_y = curr_x, curr_y
                    
                    action_text = "CURSOR MOVING"
                    text_color = (0, 255, 255) 

        cv2.putText(frame, f"ACTION: {action_text}", (20, 50), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, text_color, 3)

        cv2.imshow("Max Accuracy Smart Controller", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    hands.close()

if __name__ == "__main__":
    main()