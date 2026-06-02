# 🤖 Hans Robot Control GUI Demo

A Python GUI application for controlling collaborative robot arms, designed as a work sample for **Technoaccord Inc**.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Status](https://img.shields.io/badge/Status-Demo-yellow.svg)

---

## 📋 What This Demo Does

This is a **simulated robot control interface** for a 6-axis collaborative robot (Hans Robot brand). It demonstrates:

- **GUI Development**: Professional desktop interface built with Python Tkinter
- **Robot Control Concepts**: Joint angles, TCP (Tool Center Point), forward kinematics
- **Safety Features**: Emergency stop, speed limits, workspace boundary checking
- **Manufacturing Awareness**: Preset positions for painting and sandblasting operations
- **Clean Code Architecture**: Separation of GUI and control logic for easy integration

### Real-World Application

This type of software is used to:
- Control robot arms for painting, welding, sandblasting, and assembly
- Teach and record robot positions for repeatable manufacturing tasks
- Monitor robot status and log all movements
- Ensure operator safety with emergency stop functionality

---

## 🎯 Features

### Joint Control
- 6 joint angle sliders with real-time feedback
- Joint limits enforcement (-180° to +180°)
- Visual position indicators

### TCP Position Display
- Real-time X, Y, Z coordinates
- Orientation angles (RX, RY, RZ)
- Forward kinematics calculation

### Safety Features
- ⚠️ **Emergency Stop** button with visual alert
- Speed control slider (10-100%)
- Workspace boundary checking
- Position validation before movement

### Program Management
- Save robot programs as JSON files
- Load previously saved programs
- 4 preset positions for painting/sandblasting

### Movement Log
- Timestamped activity log
- Color-coded status messages
- Clear log functionality

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.8 or higher** (Python 3.10+ recommended)
- **Tkinter** (included with Python by default on most systems)

### Installation

#### Option 1: Clone from GitHub
```bash
git clone https://github.com/YOUR_USERNAME/robot-gui-demo.git
cd robot-gui-demo
python3 main.py
```

#### Option 2: Download ZIP
1. Click "Code" → "Download ZIP" on GitHub
2. Extract the ZIP file
3. Open terminal in the extracted folder
4. Run: `python3 main.py`

#### Option 3: Using Virtual Environment (Recommended for Development)
```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate      # Linux/Mac
# OR
venv\Scripts\activate         # Windows

# Install dependencies (minimal)
pip install -r requirements.txt

# Run the application
python3 main.py
```

---

## 📁 Project Structure

```
robot-gui-demo/
├── main.py                 # Main GUI application (Tkinter)
├── robot_controller.py     # Robot control logic & kinematics
├── requirements.txt        # Dependencies (minimal)
├── README.md               # This documentation
└── .gitignore              # Git ignore rules
```

### File Descriptions

| File | Purpose |
|------|---------|
| `main.py` | GUI application with all visual components, event handlers, and user interactions |
| `robot_controller.py` | Backend logic: joint control, forward kinematics, safety checks, program save/load |
| `requirements.txt` | Python dependencies (only standard library needed) |

---

## 🎮 How to Use the Application

### Basic Controls

#### 1. Adjusting Joint Angles
- Use the **6 sliders** on the left to control each joint
- Watch the **angle values** update in real-time (e.g., "45.0°")
- The **TCP Position** updates automatically as you move joints

#### 2. Control Buttons

| Button | What It Does |
|--------|--------------|
| ▶ **Start Program** | Begin robot program execution |
| ⏸ **Pause** | Pause current operation (resume with Start) |
| ⏹ **Stop** | Stop robot movement completely |
| 🔄 **Reset Position** | Set all joint angles to 0° |
| 🏠 **Home** | Return robot to home position (all joints at 0°) |
| 📍 **Move to Position** | Move to the TCP coordinates shown in the input fields |

#### 3. Preset Positions

Click any preset to instantly load a predefined robot configuration:

| Preset | Purpose | Joint Configuration |
|--------|---------|---------------------|
| **Paint Position 1** | Starting position for spray painting | [0°, 45°, 90°, 0°, 45°, 0°] |
| **Paint Position 2** | Secondary paint position | [30°, 45°, 90°, 0°, 45°, 0°] |
| **Sandblast Position** | Position for abrasive work | [-45°, 60°, 120°, 0°, 30°, 0°] |
| **Rest Position** | Safe resting position | [0°, 0°, 0°, 0°, 0°, 0°] |

#### 4. Speed Control
- Use the **speed slider** (top right) to set movement speed
- Range: 10% (slow, precise) to 100% (fast)
- Default: 50%

#### 5. Emergency Stop
- Click the **red ⚠ EMERGENCY STOP ⚠ button** to immediately halt all operations
- Status will flash red
- All controls are locked until program restart
- Check the **Movement Log** for the emergency stop event

#### 6. Save & Load Programs

**To Save a Program:**
1. Adjust joints to desired position
2. Click **File → Save Program**
3. Choose a location and filename (e.g., `paint_task_1.json`)

**To Load a Program:**
1. Click **File → Load Program**
2. Select a previously saved `.json` file
3. The sliders will jump to the saved position

**Program File Format:**
```json
{
  "name": "Hans Robot Program",
  "version": "1.0",
  "joints": [0, 45, 90, 0, 45, 0],
  "speed": 50,
  "description": "Robot control program for painting/sandblasting"
}
```

---

## 🔧 Technical Details

### Forward Kinematics

The TCP position is calculated using simplified forward kinematics based on DH parameters:

```python
# Joint angles → TCP coordinates
X = (shoulder_length * cos(j2) + elbow_length * cos(j2+j3)) * cos(j1)
Y = (shoulder_length * cos(j2) + elbow_length * cos(j2+j3)) * sin(j1)
Z = base_height + shoulder_length * sin(j2) + elbow_length * sin(j2+j3)
```

### Safety Architecture

```python
# Workspace boundary checking
def _check_workspace_bounds(position):
    # Validates: within reach, above floor, not too close to base
    if distance > max_reach: raise ValueError("Out of reach")
    if z < 0: raise ValueError("Below floor")
```

### Extending for Real Robots

The `RobotController` class is designed to be easily extended:

```python
# Replace simulation with real robot API
class HansRobotController(RobotController):
    def set_joint(self, joint_index, angle):
        # Call Hans Robot SDK here
        hans_robot.move_joint(joint_index, angle)
        return super().set_joint(joint_index, angle)
```

---

## 🛠️ Future Enhancements

- [ ] 3D robot visualization with OpenGL/Matplotlib
- [ ] Inverse kinematics for point-and-click positioning
- [ ] Path recording and playback
- [ ] Multiple robot support
- [ ] Integration with Hans Robot SDK
- [ ] Web interface using Streamlit/Gradio

---

## 📝 Notes for Technoaccord

This demo was created specifically for the **Python Software in Robotics** position at Technoaccord Inc.

### What This Demonstrates

| Skill | Evidence in Code |
|-------|------------------|
| **Python Proficiency** | Clean, PEP-8 compliant, type-hinted code |
| **GUI Development** | Professional Tkinter interface with proper layout |
| **Robotics Knowledge** | Joint control, kinematics, TCP, safety systems |
| **OOP Design** | Classes, separation of concerns, modular structure |
| **Documentation** | Docstrings, comments, comprehensive README |
| **Safety Awareness** | Emergency stop, limits, validation checks |
| **Readiness to Learn** | Code structured for easy extension with real APIs |

### Ready to Integrate

The modular architecture means:
- GUI (`main.py`) can remain mostly unchanged
- Controller (`robot_controller.py`) can be extended to call Hans Robot API
- Existing programs at Technoaccord can be understood and improved quickly

---

## 📄 License

MIT License - Feel free to use and modify for your own projects.

---

## 👤 Author

**Sandeep**
- Location: Near Montreal, QC
- Availability: Immediate
- Language: English

---

## 🐛 Troubleshooting

### "python3: command not found"
Try: `python main.py` (without the '3')

### "ModuleNotFoundError: No module named 'tkinter'"
Install Tkinter:
```bash
# Ubuntu/Debian
sudo apt-get install python3-tk

# Fedora
sudo dnf install python3-tkinter

# macOS (usually included with Python)
brew install python-tk
```

### GUI opens but looks different
This is normal — appearance varies by operating system and theme.

---

## 📸 Try It Out

Run the application and you'll see:

<img src="https://github.com/sandeem/interview-prep/blob/main/technoaccord_Inc/robot-gui-demo/screenshots/gui.png" width="1024">

**Try this:** Click **"Paint Position 1"** to load a preset configuration for spray painting operations!

---

*Created as a work sample for Technoaccord Inc - Python Robotics Position*
