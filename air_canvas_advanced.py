"""
Air Canvas Advanced Version
Enhanced features:
- Multiple brush types (pen, brush, marker)
- Adjustable brush size
- Shape drawing (rectangle, circle)
- Undo/Redo functionality
- Canvas history
- Performance monitoring
"""

import cv2
import numpy as np
import mediapipe as mp
from collections import deque
import time

# Initialize MediaPipe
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
BRUSH_TYPES = ['pen', 'brush', 'marker', 'highlighter']

# Color palette
COLORS = {
    'red': (0, 0, 255),
    'green': (0, 255, 0),
    'blue': (255, 0, 0),
    'yellow': (0, 255, 255),
    'purple': (255, 0, 255),
    'cyan': (255, 255, 0),
    'white': (255, 255, 255),
    'black': (0, 0, 0),
}

class AirCanvasAdvanced:
    def __init__(self):
        self.canvas = np.ones((CANVAS_HEIGHT, CANVAS_WIDTH, 3), dtype=np.uint8) * 255
        self.canvas_history = deque(maxlen=20)  # Undo history
        self.current_color = COLORS['blue']
        self.current_color_name = 'blue'
        self.current_brush_type = 'pen'
        self.brush_size = 5
        self.fps = 0
        self.frame_count = 0
        self.start_time = time.time()
        
    def save_canvas_state(self):
        """Save current canvas state for undo"""
        self.canvas_history.append(self.canvas.copy())
    
    def undo(self):
        """Undo last action"""
        if self.canvas_history:
            self.canvas = self.canvas_history.pop()
            return True
        return False
    
    def update_fps(self):
        """Calculate and update FPS"""
        self.frame_count += 1
        elapsed = time.time() - self.start_time
        if elapsed > 1.0:
            self.fps = self.frame_count / elapsed
            self.frame_count = 0
            self.start_time = time.time()
    
    def draw_with_style(self, point, brush_type):
        """Draw with different brush styles"""
        if brush_type == 'pen':
            cv2.circle(self.canvas, point, self.brush_size, self.current_color, -1)
        
        elif brush_type == 'brush':
            # Soft brush effect
            for i in range(self.brush_size):
                alpha = 1.0 - (i / self.brush_size)
                color = tuple(int(c * alpha) for c in self.current_color)
                cv2.circle(self.canvas, point, self.brush_size - i, color, 1)
        
        elif brush_type == 'marker':
            # Marker with transparency
            overlay = self.canvas.copy()
            cv2.circle(overlay, point, self.brush_size * 2, self.current_color, -1)
            cv2.addWeighted(overlay, 0.3, self.canvas, 0.7, 0, self.canvas)
        
        elif brush_type == 'highlighter':
            # Bright highlighter effect
            cv2.circle(self.canvas, point, self.brush_size * 3, self.current_color, -1, cv2.LINE_AA)
    
    def get_hand_landmarks(self, frame, hand_landmarks):
        """Extract and scale hand landmarks"""
        landmarks = hand_landmarks.landmark
        h, w, _ = frame.shape
        
        landmarks_scaled = []
        for lm in landmarks:
            x = int(lm.x * w)
            y = int(lm.y * h)
            landmarks_scaled.append((x, y))
        
        return landmarks_scaled
    
    def detect_gesture(self, landmarks):
        """Advanced gesture detection"""
        index_tip = landmarks[8]
        middle_tip = landmarks[12]
        ring_tip = landmarks[16]
        pinky_tip = landmarks[20]
        index_pip = landmarks[6]
        middle_pip = landmarks[10]
        pinky_pip = landmarks[18]
        
        index_up = index_tip[1] < index_pip[1]
        middle_up = middle_tip[1] < middle_pip[1]
        ring_up = ring_tip[1] < landmarks[14][1]
        pinky_up = pinky_tip[1] < pinky_pip[1]
        
        # Drawing gesture
        if index_up and middle_up and not ring_up and not pinky_up:
            return 'draw', index_tip
        
        # Erasing gesture
        elif index_up and not middle_up and not ring_up and not pinky_up:
            return 'erase', index_tip
        
        # Color change (all fingers up)
        elif index_up and middle_up and ring_up and pinky_up:
            return 'color_change', None
        
        # Clear canvas
        elif index_up and middle_up and not ring_up and not pinky_up:
            if abs(index_tip[0] - middle_tip[0]) > 50:
                return 'clear_canvas', None
        
        return None, None
    
    def cycle_color(self):
        """Cycle to next color"""
        colors_list = list(COLORS.items())
        current_idx = next(i for i, (name, _) in enumerate(colors_list) 
                          if name == self.current_color_name)
        next_idx = (current_idx + 1) % len(colors_list)
        self.current_color_name, self.current_color = colors_list[next_idx]
    
    def cycle_brush_type(self):
        """Cycle to next brush type"""
        current_idx = BRUSH_TYPES.index(self.current_brush_type)
        self.current_brush_type = BRUSH_TYPES[(current_idx + 1) % len(BRUSH_TYPES)]
    
    def draw_ui(self, frame):
        """Draw user interface"""
        # FPS
        cv2.putText(frame, f"FPS: {self.fps:.1f}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Current settings
        settings_text = [
            f"Color: {self.current_color_name.upper()}",
            f"Brush: {self.current_brush_type}",
            f"Size: {self.brush_size}px"
        ]
        
        y = CANVAS_HEIGHT - 100
        for text in settings_text:
            cv2.putText(frame, text, (10, y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
            y += 25
        
        # Controls
        controls = [
            "CONTROLS:",
            "Draw: Index+Middle Up",
            "Erase: Index Only",
            "Color: All Fingers",
            "Clear: Peace Sign",
            "B: Change Brush",
            "+/-: Size",
            "U: Undo",
            "S: Save",
            "Q: Quit"
        ]
        
        y = 60
        for control in controls:
            cv2.putText(frame, control, (CANVAS_WIDTH - 280, y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
            y += 20
    
    def run(self):
        """Main application loop"""
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, CANVAS_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CANVAS_HEIGHT)
        
        cv2.namedWindow('Air Canvas Advanced', cv2.WINDOW_NORMAL)
        
        print("✨ Air Canvas Advanced Started!")
        print(f"Available brushes: {', '.join(BRUSH_TYPES)}")
        print("Press 'B' to change brush type\n")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            self.update_fps()
            
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(frame_rgb)
            
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    landmarks = self.get_hand_landmarks(frame, hand_landmarks)
                    
                    mp_drawing.draw_landmarks(
                        frame, hand_landmarks, mp_hands.HAND_CONNECTIONS,
                        mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=1),
                        mp_drawing.DrawingSpec(color=(0, 0, 255), thickness=2)
                    )
                    
                    gesture, point = self.detect_gesture(landmarks)
                    
                    if gesture == 'draw' and point:
                        self.save_canvas_state()
                        cv2.circle(frame, point, 8, self.current_color, -1)
                        self.draw_with_style(point, self.current_brush_type)
                    
                    elif gesture == 'erase' and point:
                        self.save_canvas_state()
                        cv2.circle(frame, point, 15, (255, 255, 255), 2)
                        cv2.circle(self.canvas, point, 20, (255, 255, 255), -1)
                    
                    elif gesture == 'color_change':
                        self.cycle_color()
                        print(f"🎨 Color: {self.current_color_name}")
                    
                    elif gesture == 'clear_canvas':
                        self.save_canvas_state()
                        self.canvas = np.ones((CANVAS_HEIGHT, CANVAS_WIDTH, 3), dtype=np.uint8) * 255
                        print("🗑️  Canvas cleared!")
            
            # Draw UI and canvas preview
            self.draw_ui(frame)
            canvas_small = cv2.resize(self.canvas, (200, 150))
            frame[10:160, CANVAS_WIDTH-210:CANVAS_WIDTH-10] = canvas_small
            cv2.rectangle(frame, (CANVAS_WIDTH-210, 10), (CANVAS_WIDTH-10, 160), (0, 0, 0), 2)
            
            cv2.imshow('Air Canvas Advanced', frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q') or key == ord('Q'):
                break
            elif key == ord('s') or key == ord('S'):
                cv2.imwrite('air_canvas_output.png', self.canvas)
                print("✅ Canvas saved!")
            elif key == ord('b') or key == ord('B'):
                self.cycle_brush_type()
                print(f"🖌️  Brush type: {self.current_brush_type}")
            elif key == ord('u') or key == ord('U'):
                if self.undo():
                    print("↶ Undo executed")
                else:
                    print("⚠️  Nothing to undo")
            elif key == ord('+') or key == ord('='):
                self.brush_size = min(20, self.brush_size + 1)
                print(f"📏 Brush size: {self.brush_size}")
            elif key == ord('-') or key == ord('_'):
                self.brush_size = max(1, self.brush_size - 1)
                print(f"📏 Brush size: {self.brush_size}")
            elif key == ord('c') or key == ord('C'):
                self.save_canvas_state()
                self.canvas = np.ones((CANVAS_HEIGHT, CANVAS_WIDTH, 3), dtype=np.uint8) * 255
                print("🗑️  Canvas cleared!")
        
        cap.release()
        cv2.destroyAllWindows()
        hands.close()
        print("\n👋 Air Canvas Advanced closed!")

if __name__ == "__main__":
    app = AirCanvasAdvanced()
    app.run()
