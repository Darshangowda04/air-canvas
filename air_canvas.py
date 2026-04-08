import cv2
import numpy as np
import mediapipe as mp
from collections import deque

# Initialize MediaPipe Hand detector
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)
mp_drawing = mp.solutions.drawing_utils

# Constants
CANVAS_WIDTH = 1280
CANVAS_HEIGHT = 720
BRUSH_RADIUS = 8
ERASER_RADIUS = 25

# Color palette (BGR format)
COLORS = {
    'red': (0, 0, 255),
    'green': (0, 255, 0),
    'blue': (255, 0, 0),
    'yellow': (0, 255, 255),
    'purple': (255, 0, 255),
    'cyan': (255, 255, 0),
    'white': (255, 255, 255),
    'black': (0, 0, 0)
}

# Initialize drawing trail and overlay
drawing_trail = deque(maxlen=512)
drawing_overlay = None
current_color = COLORS['blue']

# State variables
is_drawing = False
is_erasing = False
current_color_name = 'blue'

def draw_color_palette(frame):
    """Draw color palette on the frame"""
    palette_y = 10
    palette_x = 10
    box_size = 35
    spacing = 3
    
    colors_list = list(COLORS.items())
    
    for idx, (color_name, color_value) in enumerate(colors_list):
        x = palette_x + idx * (box_size + spacing)
        y = palette_y
        
        # Draw color box
        cv2.rectangle(frame, (x, y), (x + box_size, y + box_size), color_value, -1)
        
        # Highlight current color
        if color_name == current_color_name:
            cv2.rectangle(frame, (x - 3, y - 3), (x + box_size + 3, y + box_size + 3), (255, 255, 255), 3)
        else:
            cv2.rectangle(frame, (x, y), (x + box_size, y + box_size), (0, 0, 0), 2)

def draw_instructions(frame):
    """Draw control instructions on the frame"""
    # Draw semi-transparent background for instructions
    overlay = frame.copy()
    cv2.rectangle(overlay, (CANVAS_WIDTH - 380, CANVAS_HEIGHT - 160), (CANVAS_WIDTH - 5, CANVAS_HEIGHT - 5), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
    
    instructions = [
        "GESTURES:",
        "✌ Index+Middle: Draw",
        "☝ Index Only: Erase",
        "✋ All Fingers: Color",
        "✌ Peace: Clear",
        "Q: Quit | S: Save"
    ]
    
    y_pos = CANVAS_HEIGHT - 150
    cv2.putText(frame, instructions[0], (CANVAS_WIDTH - 370, y_pos), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    y_pos += 25
    for instruction in instructions[1:]:
        cv2.putText(frame, instruction, (CANVAS_WIDTH - 370, y_pos), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        y_pos += 22

def get_hand_landmarks(frame, hand_landmarks):
    """Extract relevant hand landmarks"""
    landmarks = hand_landmarks.landmark
    h, w, _ = frame.shape
    
    # Scale landmarks to frame coordinates
    landmarks_scaled = []
    for lm in landmarks:
        x = int(lm.x * w)
        y = int(lm.y * h)
        landmarks_scaled.append((x, y))
    
    return landmarks_scaled

def detect_gesture(landmarks):
    """Detect gesture based on finger positions"""
    # Get tip positions (8=index, 12=middle, 16=ring, 20=pinky, 4=thumb)
    index_tip = landmarks[8]
    middle_tip = landmarks[12]
    ring_tip = landmarks[16]
    pinky_tip = landmarks[20]
    index_pip = landmarks[6]  # Index PIP joint
    middle_pip = landmarks[10]  # Middle PIP joint
    pinky_pip = landmarks[18]  # Pinky PIP joint
    
    # Calculate distances (up = higher y value is lower in image)
    index_up = index_tip[1] < index_pip[1]
    middle_up = middle_tip[1] < middle_pip[1]
    ring_up = ring_tip[1] < landmarks[14][1]
    pinky_up = pinky_tip[1] < pinky_pip[1]
    
    # Detect gestures
    # Drawing: Index + Middle up
    if index_up and middle_up and not ring_up and not pinky_up:
        return 'draw', index_tip
    
    # Erasing: Only index up
    elif index_up and not middle_up and not ring_up and not pinky_up:
        return 'erase', index_tip
    
    # Color change: Pinky up (all fingers up)
    elif index_up and middle_up and ring_up and pinky_up:
        return 'color_change', None
    
    # Clear canvas: Peace sign (index + middle up, rest down)
    elif index_up and middle_up and not ring_up and not pinky_up:
        # Additional check - if hand is open it's peace sign
        if abs(index_tip[0] - middle_tip[0]) > 50:
            return 'clear_canvas', None
    
    return None, None

def cycle_color():
    """Cycle to the next color"""
    global current_color, current_color_name
    colors_list = list(COLORS.items())
    current_idx = next(i for i, (name, _) in enumerate(colors_list) if name == current_color_name)
    next_idx = (current_idx + 1) % len(colors_list)
    current_color_name, current_color = colors_list[next_idx]

def main():
    global drawing_overlay, drawing_trail, current_color, is_drawing, is_erasing, current_color_name
    
    # Open webcam
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CANVAS_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CANVAS_HEIGHT)
    
    # Create persistent drawing overlay
    drawing_overlay = np.zeros((CANVAS_HEIGHT, CANVAS_WIDTH, 3), dtype=np.uint8)
    
    # Create window
    cv2.namedWindow('✨ Air Canvas', cv2.WINDOW_NORMAL)
    cv2.resizeWindow('✨ Air Canvas', CANVAS_WIDTH, CANVAS_HEIGHT)
    
    print("✨ Air Canvas Started!")
    print("📍 Tracking hand gestures...")
    print("Draw directly on your camera feed!")
    print("Press 'Q' to quit\n")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Flip frame horizontally for selfie view
        frame = cv2.flip(frame, 1)
        
        # Blend the drawing overlay with the camera frame
        blended_frame = cv2.addWeighted(frame, 0.8, drawing_overlay, 0.2, 0)
        
        # Convert to RGB for hand detection
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Detect hands
        results = hands.process(frame_rgb)
        
        if results.multi_hand_landmarks and results.multi_handedness:
            for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
                # Get landmarks
                landmarks = get_hand_landmarks(blended_frame, hand_landmarks)
                
                # Draw hand skeleton
                mp_drawing.draw_landmarks(
                    blended_frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS,
                    mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=1),
                    mp_drawing.DrawingSpec(color=(0, 0, 255), thickness=2)
                )
                
                # Detect gesture
                gesture, point = detect_gesture(landmarks)
                
                if gesture == 'draw' and point:
                    # Draw on both the frame and the overlay
                    cv2.circle(blended_frame, point, 10, current_color, -1)
                    cv2.circle(drawing_overlay, point, BRUSH_RADIUS, current_color, -1)
                    drawing_trail.append(point)
                
                elif gesture == 'erase' and point:
                    # Erase from overlay
                    cv2.circle(blended_frame, point, 18, (200, 200, 200), 3)
                    cv2.circle(drawing_overlay, point, ERASER_RADIUS, (0, 0, 0), -1)
                
                elif gesture == 'color_change':
                    cycle_color()
                    print(f"🎨 Color changed to: {current_color_name}")
                
                elif gesture == 'clear_canvas':
                    drawing_overlay = np.zeros((CANVAS_HEIGHT, CANVAS_WIDTH, 3), dtype=np.uint8)
                    drawing_trail.clear()
                    print("🗑️  Canvas cleared!")
        
        # Draw UI elements on the frame
        draw_color_palette(blended_frame)
        draw_instructions(blended_frame)
        
        # Display current color info
        color_text = f"🎨 {current_color_name.upper()}"
        cv2.putText(blended_frame, color_text, (15, CANVAS_HEIGHT - 20), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, current_color, 2)
        
        # Display frame
        cv2.imshow('✨ Air Canvas', blended_frame)
        
        # Handle keyboard input
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == ord('Q'):
            break
        elif key == ord('s') or key == ord('S'):
            # Save drawing overlay
            filename = 'air_canvas_output.png'
            cv2.imwrite(filename, drawing_overlay)
            print(f"✅ Canvas saved as {filename}")
        elif key == ord('c') or key == ord('C'):
            # Clear canvas
            drawing_overlay = np.zeros((CANVAS_HEIGHT, CANVAS_WIDTH, 3), dtype=np.uint8)
            drawing_trail.clear()
            print("🗑️  Canvas cleared!")
    
    # Cleanup
    cap.release()
    cv2.destroyAllWindows()
    hands.close()
    print("\n👋 Air Canvas closed!")

if __name__ == "__main__":
    main()
