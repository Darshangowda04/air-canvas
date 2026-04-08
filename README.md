# 🎨 Air Canvas

A real-time hand gesture recognition drawing application that lets you create art in the air using your webcam!

## ✨ Features

- **✋ Hand Gesture Tracking** - Detects and tracks hand movements in real-time using MediaPipe
- **🎨 Draw with Air** - Use your fingers to draw on a virtual canvas
- **🌈 Color Selection** - Multiple colors available (red, green, blue, yellow, purple, cyan, white, black)
- **🧹 Eraser Tool** - Erase parts of your drawing with a specific gesture
- **🗑️ Clear Canvas** - Quickly clear the entire canvas with a peace sign gesture
- **💾 Save Drawings** - Save your artwork as PNG images

## 🎯 Gestures

| Gesture | Action | Notes |
|---------|--------|-------|
| **Index + Middle Up** | Draw | Keep both fingers extended upward |
| **Index Only Up** | Erase | Only index finger extended |
| **All Fingers Up** | Change Color | Open hand gesture |
| **Peace Sign** | Clear Canvas | Index and middle fingers separated |
| **Q Key** | Quit | Exit the application |
| **S Key** | Save | Save current canvas as PNG |
| **C Key** | Clear | Clear canvas manually |

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- Webcam
- 2GB RAM minimum

### Setup Steps

1. **Clone or navigate to the project directory:**
   ```bash
   cd air-canvas
   ```

2. **Create a virtual environment (optional but recommended):**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate
   
   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## 🎮 How to Use

1. **Start the application:**
   ```bash
   python air_canvas.py
   ```

2. **Position yourself in front of the webcam** - Make sure your hand is clearly visible

3. **Use gestures to interact:**
   - Extend two fingers (index + middle) to draw
   - Raise just your index finger to erase
   - Open all fingers to change colors
   - Make a peace sign to clear the canvas

4. **Save your masterpiece:**
   - Press `S` to save your drawing as `air_canvas_output.png`

5. **Exit:**
   - Press `Q` to quit the application

## 🔧 Technical Stack

- **OpenCV** - Video capture and image processing
- **MediaPipe** - Hand landmark detection and gesture recognition
- **NumPy** - Array operations for canvas handling

## 📊 How It Works

1. **Hand Detection**: MediaPipe identifies up to 21 hand landmarks (knuckles, fingertips, etc.)
2. **Gesture Recognition**: Analyzes finger positions to determine the current gesture
3. **Real-time Drawing**: Converts finger positions to canvas coordinates
4. **Color Management**: Supports 8 different colors with smooth color transitions

## 🎨 Color Palette

The following colors are available (press All Fingers Up to cycle through):
- ❤️ Red
- 💚 Green
- 💙 Blue
- 💛 Yellow
- 💜 Purple
- 🮵 Cyan
- ⚪ White
- ⚫ Black

## 🐛 Troubleshooting

### "No module named 'cv2'" or "No module named 'mediapipe'"
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

### Hand not detected
- Ensure good lighting
- Keep hand fully visible in frame
- Move hand more slowly for consistent tracking
- Try adjusting the detector confidence values in the code

### Camera not opening
- Check if another application is using your webcam
- Try using a different camera if available
- Restart the application

### Shaky/jittery drawing
- This is normal with hand gestures. The real-time nature of hand tracking can cause slight jitter.
- Use slower, deliberate movements for smoother results

## 🎓 Learning Outcomes

This project demonstrates:
- Computer vision fundamentals
- Real-time gesture recognition
- Hand landmark detection using machine learning
- Multi-threaded frame processing
- Interactive canvas manipulation
- State management in real-time applications

## 📈 Possible Enhancements

- [ ] Add brush size adjustment
- [ ] Implement undo/redo functionality
- [ ] Add more gesture types (thumb up for shapes)
- [ ] Support two-handed gestures
- [ ] Add shape drawing modes (rectangles, circles)
- [ ] Implement ML model for custom gesture recognition
- [ ] Add GUI for settings
- [ ] Support for multiple drawing layers

## 📝 License

This project is open source and available for personal and educational use.

## 🤝 Contributing

Feel free to fork, modify, and improve this project! Some ideas:
- More advanced gesture recognition
- Performance optimizations
- UI improvements
- Additional features (layers, filters, etc.)

## 📧 Contact & Support

For issues, questions, or suggestions, feel free to reach out!

---

**Happy Drawing! 🎨✨**

Built with ❤️ using Computer Vision and Gesture Recognition
