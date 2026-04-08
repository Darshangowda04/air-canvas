# Air Canvas Configuration File
# Modify these settings to customize the application

# Canvas settings
CANVAS_WIDTH = 1280
CANVAS_HEIGHT = 720

# Drawing settings
BRUSH_RADIUS = 5  # Size of brush strokes
ERASER_RADIUS = 20  # Size of eraser
BRUSH_COLOR_DEFAULT = 'blue'  # Default drawing color

# Hand detection settings
MIN_DETECTION_CONFIDENCE = 0.7  # Minimum confidence for hand detection (0-1)
MIN_TRACKING_CONFIDENCE = 0.5  # Minimum confidence for hand tracking (0-1)
MAX_NUM_HANDS = 1  # Maximum hands to detect

# Display settings
SHOW_HAND_LANDMARKS = True  # Show skeleton overlay on hand
SHOW_CANVAS_PREVIEW = True  # Show small preview of canvas
SHOW_INSTRUCTIONS = True  # Show control instructions
SHOW_FPS = False  # Show frames per second

# Color palette (BGR format - OpenCV uses BGR not RGB)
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

# Output settings
OUTPUT_FILENAME = 'air_canvas_output.png'
OUTPUT_DIRECTORY = './'  # Current directory
AUTO_SAVE_ON_EXIT = False  # Automatically save when closing app

# Gesture sensitivity (adjust if gestures aren't recognized well)
FINGER_UP_THRESHOLD = 0.1  # How far finger needs to be raised (0-1)
MIN_FINGER_DISTANCE = 30  # Minimum distance between fingers for peace sign
