"""
Air Canvas Web Interface
A Flask web server that provides a visual interface for Air Canvas
"""

import cv2
import numpy as np
import mediapipe as mp
from flask import Flask, render_template, jsonify, send_file
from flask_cors import CORS
import threading
import base64
import io
from collections import deque
import json
from datetime import datetime

# Initialize Flask
app = Flask(__name__)
CORS(app)

# MediaPipe setup
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)
mp_drawing = mp.solutions.drawing_utils

# Canvas settings
CANVAS_WIDTH = 1280
CANVAS_HEIGHT = 720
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

# Global state
class AppState:
    def __init__(self):
        self.canvas = np.ones((CANVAS_HEIGHT, CANVAS_WIDTH, 3), dtype=np.uint8) * 255
        self.current_color = COLORS['blue']
        self.current_color_name = 'blue'
        self.frame = None
        self.is_drawing = False
        self.gesture_status = "Waiting..."
        self.hand_detected = False
        self.drawing_points = deque(maxlen=100)
        self.last_gesture = ""
        self.stats = {
            'strokes': 0,
            'colors_used': ['blue'],
            'session_time': 0,
            'canvas_size': f"{CANVAS_WIDTH}x{CANVAS_HEIGHT}"
        }
        self.start_time = datetime.now()
        self.is_running = True

state = AppState()
cap = None
processing_thread = None

def get_hand_landmarks(frame, hand_landmarks):
    """Extract and scale hand landmarks"""
    landmarks = hand_landmarks.landmark
    h, w, _ = frame.shape
    
    landmarks_scaled = []
    for lm in landmarks:
        x = int(lm.x * w)
        y = int(lm.y * h)
        landmarks_scaled.append((x, y))
    
    return landmarks_scaled

def detect_gesture(landmarks):
    """Detect gesture from hand landmarks"""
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
    
    if index_up and middle_up and not ring_up and not pinky_up:
        return 'draw', index_tip
    elif index_up and not middle_up and not ring_up and not pinky_up:
        return 'erase', index_tip
    elif index_up and middle_up and ring_up and pinky_up:
        return 'color_change', None
    elif index_up and middle_up and not ring_up and not pinky_up:
        if abs(index_tip[0] - middle_tip[0]) > 50:
            return 'clear_canvas', None
    
    return None, None

def cycle_color():
    """Cycle to next color"""
    colors_list = list(COLORS.items())
    current_idx = next(i for i, (name, _) in enumerate(colors_list) 
                      if name == state.current_color_name)
    next_idx = (current_idx + 1) % len(colors_list)
    state.current_color_name, state.current_color = colors_list[next_idx]
    
    if state.current_color_name not in state.stats['colors_used']:
        state.stats['colors_used'].append(state.current_color_name)

def process_frames():
    """Process video frames and detect gestures"""
    global cap
    
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CANVAS_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CANVAS_HEIGHT)
    
    while state.is_running:
        ret, frame = cap.read()
        if not ret:
            continue
        
        frame = cv2.flip(frame, 1)
        state.frame = frame.copy()
        
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(frame_rgb)
        
        state.hand_detected = False
        state.gesture_status = "No hand detected"
        
        if results.multi_hand_landmarks:
            state.hand_detected = True
            
            for hand_landmarks in results.multi_hand_landmarks:
                landmarks = get_hand_landmarks(frame, hand_landmarks)
                
                mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS,
                    mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=1),
                    mp_drawing.DrawingSpec(color=(0, 0, 255), thickness=2)
                )
                
                gesture, point = detect_gesture(landmarks)
                
                if gesture == 'draw' and point:
                    state.gesture_status = "Drawing..."
                    state.last_gesture = "Draw"
                    cv2.circle(frame, point, 8, state.current_color, -1)
                    cv2.circle(state.canvas, point, 5, state.current_color, -1)
                    state.is_drawing = True
                    state.stats['strokes'] += 1
                
                elif gesture == 'erase' and point:
                    state.gesture_status = "Erasing..."
                    state.last_gesture = "Erase"
                    cv2.circle(frame, point, 15, (255, 255, 255), 2)
                    cv2.circle(state.canvas, point, 20, (255, 255, 255), -1)
                
                elif gesture == 'color_change':
                    state.gesture_status = "Changing Color..."
                    state.last_gesture = "Color Change"
                    cycle_color()
                    print(f"🎨 Color changed to: {state.current_color_name}")
                
                elif gesture == 'clear_canvas':
                    state.gesture_status = "Canvas Cleared!"
                    state.last_gesture = "Clear"
                    state.canvas = np.ones((CANVAS_HEIGHT, CANVAS_WIDTH, 3), dtype=np.uint8) * 255
                    print("🗑️  Canvas cleared!")
        
        # Update session time
        state.stats['session_time'] = int((datetime.now() - state.start_time).total_seconds())
        
        state.frame = frame

def start_processing():
    """Start the frame processing thread"""
    global processing_thread
    processing_thread = threading.Thread(target=process_frames, daemon=True)
    processing_thread.start()

def frame_to_base64(frame):
    """Convert OpenCV frame to base64"""
    if frame is None:
        return None
    
    ret, buffer = cv2.imencode('.jpg', frame)
    frame_data = base64.b64encode(buffer).decode('utf-8')
    return f"data:image/jpeg;base64,{frame_data}"

def canvas_to_base64(canvas):
    """Convert canvas to base64"""
    if canvas is None:
        return None
    
    ret, buffer = cv2.imencode('.jpg', canvas)
    canvas_data = base64.b64encode(buffer).decode('utf-8')
    return f"data:image/jpeg;base64,{canvas_data}"

# Routes

@app.route('/')
def index():
    """Serve main dashboard"""
    return render_template('index.html')

@app.route('/api/frame')
def get_frame():
    """Get current frame with hand detection"""
    if state.frame is None:
        return jsonify({'error': 'No frame available'}), 404
    
    return jsonify({
        'frame': frame_to_base64(state.frame),
        'hand_detected': state.hand_detected,
        'gesture': state.last_gesture,
        'gesture_status': state.gesture_status
    })

@app.route('/api/canvas')
def get_canvas():
    """Get current canvas"""
    if state.canvas is None:
        return jsonify({'error': 'No canvas available'}), 404
    
    return jsonify({
        'canvas': canvas_to_base64(state.canvas),
        'color': state.current_color_name
    })

@app.route('/api/status')
def get_status():
    """Get application status"""
    return jsonify({
        'running': state.is_running,
        'hand_detected': state.hand_detected,
        'current_color': state.current_color_name,
        'canvas_width': CANVAS_WIDTH,
        'canvas_height': CANVAS_HEIGHT,
        'gesture_status': state.gesture_status,
        'stats': state.stats
    })

@app.route('/api/control/<action>', methods=['POST'])
def control(action):
    """Control canvas actions"""
    if action == 'clear':
        state.canvas = np.ones((CANVAS_HEIGHT, CANVAS_WIDTH, 3), dtype=np.uint8) * 255
        return jsonify({'status': 'Canvas cleared'})
    
    elif action == 'color_cycle':
        cycle_color()
        return jsonify({'status': f'Color changed to {state.current_color_name}'})
    
    elif action == 'save':
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'air_canvas_{timestamp}.png'
        cv2.imwrite(filename, state.canvas)
        return jsonify({'status': f'Canvas saved as {filename}'})
    
    return jsonify({'status': 'Unknown action'}), 400

@app.route('/api/download-canvas')
def download_canvas():
    """Download current canvas as PNG"""
    _, buffer = cv2.imencode('.png', state.canvas)
    img_io = io.BytesIO(buffer)
    img_io.seek(0)
    return send_file(
        img_io,
        mimetype='image/png',
        as_attachment=True,
        download_name=f'air_canvas_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
    )

@app.route('/api/colors')
def get_colors():
    """Get available colors"""
    color_list = []
    for name, bgr in COLORS.items():
        r, g, b = bgr[2], bgr[1], bgr[0]  # Convert BGR to RGB
        hex_color = f'#{r:02x}{g:02x}{b:02x}'
        color_list.append({
            'name': name,
            'hex': hex_color,
            'active': name == state.current_color_name
        })
    
    return jsonify(color_list)

@app.route('/api/gestures')
def get_gestures():
    """Get available gestures"""
    gestures = [
        {'name': 'Draw', 'description': 'Index + Middle up', 'emoji': '✏️'},
        {'name': 'Erase', 'description': 'Index only', 'emoji': '🧹'},
        {'name': 'Color Change', 'description': 'All fingers up', 'emoji': '🎨'},
        {'name': 'Clear', 'description': 'Peace sign', 'emoji': '✌️'},
    ]
    return jsonify(gestures)

if __name__ == '__main__':
    print("🚀 Initializing Air Canvas Web Interface...")
    start_processing()
    
    print("✨ Air Canvas Web Server Running!")
    print("📱 Open your browser: http://localhost:5000")
    print("Press Ctrl+C to stop\n")
    
    try:
        app.run(debug=False, host='0.0.0.0', port=5000, threaded=True)
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
        state.is_running = False
        if cap:
            cap.release()
        hands.close()
