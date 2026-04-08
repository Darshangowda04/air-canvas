# 📁 Project Structure

```
air-canvas/
│
├── 📄 air_canvas.py                 # Main application (standard version)
├── 📄 air_canvas_advanced.py        # Advanced version with more features
├── 📄 setup.py                      # Setup and dependency checker
├── 📄 config.py                     # Configuration constants
│
├── 📋 README.md                     # Comprehensive documentation
├── 📋 QUICKSTART.md                 # Quick start guide (30 seconds)
├── 📋 PROJECT_STRUCTURE.md          # This file
│
├── 📦 requirements.txt              # Python dependencies
├── 📦 .gitignore                    # Git ignore rules
│
└── 📁 output/                       # (Auto-created) Saved canvas images
    └── air_canvas_output.png
```

## 📄 File Descriptions

### Core Application Files

#### `air_canvas.py` (Standard Version)
- **Purpose**: Main Air Canvas application with all core features
- **Features**: Drawing, erasing, color selection, canvas clearing, save
- **Size**: ~300 lines of code
- **Best for**: Getting started, learning hand gesture recognition
- **Entry point**: `python air_canvas.py`

#### `air_canvas_advanced.py` (Advanced Version)
- **Purpose**: Extended version with professional-grade features
- **Additional Features**:
  - Multiple brush styles (pen, brush, marker, highlighter)
  - Adjustable brush size (+/- keys)
  - Undo/Redo functionality
  - FPS monitoring
  - Advanced brush rendering
- **Size**: ~400 lines of code
- **Best for**: Power users, extended projects
- **Entry point**: `python air_canvas_advanced.py`

### Configuration & Setup

#### `config.py`
- **Purpose**: Centralized configuration management
- **Contains**:
  - Canvas dimensions
  - Brush settings
  - Hand detection parameters
  - Color definitions
  - Display toggles
- **Usage**: Can be imported to customize settings in your own scripts

#### `setup.py`
- **Purpose**: Automated dependency checking and installation
- **Features**:
  - Verifies all required packages
  - Installs missing dependencies
  - Checks camera availability
  - Displays system information
- **Usage**: `python setup.py` (run before first use)

### Documentation Files

#### `README.md`
- Comprehensive documentation
- Feature overview
- Installation instructions
- Usage guide with gesture table
- Troubleshooting section
- Technical details
- Enhancement ideas

#### `QUICKSTART.md`
- 30-second setup guide
- Common problems and solutions
- Quick feature checklist
- Ideal for experienced developers

#### `PROJECT_STRUCTURE.md`
- This file
- Project layout and descriptions
- Development guidelines

### Dependency Management

#### `requirements.txt`
```
opencv-python==4.8.1.78
mediapipe==0.10.8
numpy==1.24.3
```
- Install with: `pip install -r requirements.txt`

#### `.gitignore`
- Python cache directories
- Virtual environment folders
- IDE settings
- Generated output files
- OS-specific files

## 🚀 Quick Navigation

**First time user?**
→ Read [QUICKSTART.md](QUICKSTART.md)

**Want full documentation?**
→ Read [README.md](README.md)

**Ready to code?**
→ Start with [air_canvas.py](air_canvas.py)

**Need more features?**
→ Use [air_canvas_advanced.py](air_canvas_advanced.py)

**Customizing settings?**
→ Edit [config.py](config.py)

## 🔧 Development Workflow

### Initial Setup
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Or use automated setup
python setup.py

# 3. Run application
python air_canvas.py
```

### File Organization Logic

```
air_canvas/
├── Core Files          → Direct application code
├── Config Files        → Customization and setup
├── Docs                → User guidance and reference
├── Dependency Info     → requirements.txt
└── VCS Config          → .gitignore
```

## 💡 Extending the Project

### Adding New Features

1. **Modifying Gestures**: Edit the `detect_gesture()` function in `air_canvas.py`
2. **Adding Colors**: Update the `COLORS` dictionary in `config.py`
3. **Custom Brush Types**: Add new functions to `draw_with_style()` in `air_canvas_advanced.py`
4. **Performance Optimization**: Check `update_fps()` and frame processing pipeline

### Import Patterns

```python
# Using config in your own script
from config import CANVAS_WIDTH, COLORS, MIN_DETECTION_CONFIDENCE

# Running setup checks
import subprocess
subprocess.run(['python', 'setup.py'])

# Using advanced version components
from air_canvas_advanced import AirCanvasAdvanced
```

## 📊 Key Dependencies

| Package | Purpose | Version |
|---------|---------|---------|
| OpenCV (cv2) | Video capture & image processing | 4.8.1.78 |
| MediaPipe | Hand landmark detection & tracking | 0.10.8 |
| NumPy | Array operations & image manipulation | 1.24.3 |

## 🎯 Project Statistics

- **Total Lines of Code**: ~700+ (both versions)
- **Number of Files**: 8
- **Documentation**: ~1000+ lines
- **Gesture Types Supported**: 5+
- **Colors Available**: 8
- **Brush Styles**: 4 (advanced version)

## 🔄 Version Comparison

| Feature | Standard | Advanced |
|---------|----------|----------|
| Draw | ✅ | ✅ |
| Erase | ✅ | ✅ |
| Colors | ✅ (8) | ✅ (8) |
| Clear Canvas | ✅ | ✅ |
| Save Drawing | ✅ | ✅ |
| Brush Types | 1 | 4 |
| Brush Resizing | ❌ | ✅ |
| Undo/Redo | ❌ | ✅ |
| FPS Monitor | ❌ | ✅ |
| File Size | ~300 lines | ~400 lines |

## 📝 Getting Help

1. Check [README.md](README.md#-troubleshooting) for common issues
2. Review [QUICKSTART.md](QUICKSTART.md#troubleshooting-in-10-seconds) for quick fixes
3. Check file comments in the Python files
4. Review gesture detection logic in `detect_gesture()` function

---

**Happy coding! 🎨✨**
