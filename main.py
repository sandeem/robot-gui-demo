#!/usr/bin/env python3
"""
Robot Control GUI Demo
A graphical interface for controlling a collaborative robot arm.

Created by: Sandeep
Purpose: Work sample for Technoaccord Inc - Python Robotics Position
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime
import math
from robot_controller import RobotController


class RobotControlGUI:
    """Main GUI application for robot control."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Hans Robot Control Panel")
        self.root.geometry("900x700")
        self.root.configure(bg='#2b2b2b')
        
        # Initialize robot controller
        self.robot = RobotController()
        
        # Variables for joint controls
        self.joint_vars = [tk.DoubleVar(value=0.0) for _ in range(6)]
        self.speed_var = tk.DoubleVar(value=50.0)
        self.coord_vars = {
            'x': tk.DoubleVar(value=0.0),
            'y': tk.DoubleVar(value=0.0),
            'z': tk.DoubleVar(value=0.0),
            'rx': tk.DoubleVar(value=0.0),
            'ry': tk.DoubleVar(value=0.0),
            'rz': tk.DoubleVar(value=0.0)
        }
        
        self.is_running = False
        self.emergency_stop = False
        
        # Build the interface
        self._create_menu()
        self._create_main_layout()
        self._update_display()
        
    def _create_menu(self):
        """Create the menu bar."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Save Program", command=self._save_program)
        file_menu.add_command(label="Load Program", command=self._load_program)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self._show_about)
        
    def _create_main_layout(self):
        """Create the main application layout."""
        # Style configuration
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TFrame', background='#2b2b2b')
        style.configure('TLabel', background='#2b2b2b', foreground='white', font=('Arial', 10))
        style.configure('TButton', font=('Arial', 10, 'bold'))
        style.configure('Header.TLabel', font=('Arial', 12, 'bold'), foreground='#00ff00')
        
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky="nsew")
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # === Top Section: Status and Emergency Stop ===
        self._create_status_panel(main_frame)
        
        # === Left Section: Joint Controls ===
        self._create_joint_controls(main_frame)
        
        # === Center Section: Coordinates and Actions ===
        self._create_action_panel(main_frame)
        
        # === Right Section: Movement Log ===
        self._create_log_panel(main_frame)
        
    def _create_status_panel(self, parent):
        """Create the status panel with emergency stop."""
        status_frame = ttk.Frame(parent)
        status_frame.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 10))
        
        # Status indicator
        ttk.Label(status_frame, text="Status:", style='Header.TLabel').pack(side=tk.LEFT, padx=5)
        self.status_label = ttk.Label(status_frame, text="READY", foreground='#00ff00')
        self.status_label.pack(side=tk.LEFT, padx=5)
        
        # Separator
        ttk.Separator(status_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=20)
        
        # Speed control
        ttk.Label(status_frame, text="Speed:").pack(side=tk.LEFT, padx=5)
        speed_scale = ttk.Scale(status_frame, from_=10, to=100, variable=self.speed_var, 
                                orient=tk.HORIZONTAL, length=150)
        speed_scale.pack(side=tk.LEFT, padx=5)
        self.speed_display = ttk.Label(status_frame, text="50%")
        self.speed_display.pack(side=tk.LEFT, padx=5)
        speed_scale.configure(command=self._update_speed_display)
        
        # Emergency Stop Button
        self.estop_btn = tk.Button(status_frame, text="⚠ EMERGENCY STOP ⚠", 
                                   bg='red', fg='white', font=('Arial', 12, 'bold'),
                                   width=20, height=1, command=self._emergency_stop)
        self.estop_btn.pack(side=tk.RIGHT, padx=10)
        
    def _create_joint_controls(self, parent):
        """Create joint angle control sliders."""
        joint_frame = ttk.LabelFrame(parent, text="Joint Angles (degrees)", padding="10")
        joint_frame.grid(row=1, column=0, sticky="nsew", padx=(0, 10), pady=5)
        
        joint_names = ['Joint 1 (Base)', 'Joint 2 (Shoulder)', 'Joint 3 (Elbow)',
                       'Joint 4 (Wrist 1)', 'Joint 5 (Wrist 2)', 'Joint 6 (Wrist 3)']
        
        for i, name in enumerate(joint_names):
            frame = ttk.Frame(joint_frame)
            frame.pack(fill=tk.X, pady=3)
            
            ttk.Label(frame, text=name, width=18).pack(side=tk.LEFT)
            
            slider = ttk.Scale(frame, from_=-180, to=180, variable=self.joint_vars[i],
                              orient=tk.HORIZONTAL, length=150,
                              command=lambda v, idx=i: self._on_joint_change(idx))
            slider.pack(side=tk.LEFT, padx=5)
            
            value_label = ttk.Label(frame, text="0.0°", width=8)
            value_label.pack(side=tk.LEFT)
            setattr(self, f'joint_label_{i}', value_label)
            
    def _create_action_panel(self, parent):
        """Create the action panel with coordinates and control buttons."""
        action_frame = ttk.Frame(parent)
        action_frame.grid(row=1, column=1, sticky="nsew", padx=10, pady=5)
        
        # --- TCP Coordinates ---
        coord_frame = ttk.LabelFrame(action_frame, text="TCP Position", padding="10")
        coord_frame.pack(fill=tk.X, pady=(0, 10))
        
        coord_labels = [('X:', 'x'), ('Y:', 'y'), ('Z:', 'z'),
                        ('RX:', 'rx'), ('RY:', 'ry'), ('RZ:', 'rz')]
        
        for i, (label, key) in enumerate(coord_labels):
            row, col = divmod(i, 3)
            frame = ttk.Frame(coord_frame)
            frame.grid(row=row, column=col, padx=5, pady=2, sticky='w')
            
            ttk.Label(frame, text=label).pack(side=tk.LEFT)
            entry = ttk.Entry(frame, textvariable=self.coord_vars[key], width=10)
            entry.pack(side=tk.LEFT, padx=2)
            
        # --- Control Buttons ---
        btn_frame = ttk.LabelFrame(action_frame, text="Robot Control", padding="10")
        btn_frame.pack(fill=tk.X, pady=5)
        
        buttons = [
            ("▶ Start Program", self._start_program, '#00aa00'),
            ("⏸ Pause", self._pause_program, '#ffaa00'),
            ("⏹ Stop", self._stop_program, '#ff5500'),
            ("🔄 Reset Position", self._reset_position, '#0055ff'),
            ("🏠 Home", self._home_robot, '#5555ff'),
            ("📍 Move to Position", self._move_to_position, '#00aaaa'),
        ]
        
        for i, (text, command, color) in enumerate(buttons):
            row, col = divmod(i, 2)
            btn = tk.Button(btn_frame, text=text, command=command,
                           bg=color, fg='white', font=('Arial', 10),
                           width=18, height=1)
            btn.grid(row=row, column=col, padx=5, pady=3, sticky='ew')
            
        # --- Preset Positions ---
        preset_frame = ttk.LabelFrame(action_frame, text="Preset Positions", padding="10")
        preset_frame.pack(fill=tk.X, pady=5)
        
        presets = [
            ("Paint Position 1", [0, 45, 90, 0, 45, 0]),
            ("Paint Position 2", [30, 45, 90, 0, 45, 0]),
            ("Sandblast Position", [-45, 60, 120, 0, 30, 0]),
            ("Rest Position", [0, 0, 0, 0, 0, 0]),
        ]
        
        for i, (name, angles) in enumerate(presets):
            row, col = divmod(i, 2)
            btn = ttk.Button(preset_frame, text=name,
                            command=lambda a=angles: self._load_preset(a))
            btn.grid(row=row, column=col, padx=5, pady=2, sticky='ew')
            
    def _create_log_panel(self, parent):
        """Create the movement log panel."""
        log_frame = ttk.LabelFrame(parent, text="Movement Log", padding="10")
        log_frame.grid(row=1, column=2, sticky="nsew", padx=(10, 0), pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, width=35, height=20,
                                                   bg='#1a1a1a', fg='#00ff00',
                                                   font=('Consolas', 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Clear log button
        ttk.Button(log_frame, text="Clear Log", command=self._clear_log).pack(pady=5)
        
    # === Event Handlers ===
    
    def _on_joint_change(self, joint_idx):
        """Handle joint slider changes."""
        value = self.joint_vars[joint_idx].get()
        label = getattr(self, f'joint_label_{joint_idx}')
        label.configure(text=f"{value:.1f}°")
        
        # Update robot controller
        self.robot.set_joint(joint_idx, value)
        self._update_display()
        
    def _update_speed_display(self, value=None):
        """Update speed display label."""
        speed = self.speed_var.get()
        self.speed_display.configure(text=f"{speed:.0f}%")
        self.robot.set_speed(speed)
        
    def _update_display(self):
        """Update TCP position display based on joint angles."""
        coords = self.robot.get_tcp_position()
        for key, value in coords.items():
            self.coord_vars[key].set(round(value, 2))
            
    def _log_message(self, message, level="INFO"):
        """Add a message to the movement log."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {message}\n"
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        
    def _clear_log(self):
        """Clear the movement log."""
        self.log_text.delete(1.0, tk.END)
        self._log_message("Log cleared")
        
    def _update_status(self, status, color='#00ff00'):
        """Update the status display."""
        self.status_label.configure(text=status, foreground=color)
        
    # === Robot Control Actions ===
    
    def _start_program(self):
        """Start the robot program."""
        if self.emergency_stop:
            messagebox.showerror("Error", "Emergency stop active! Reset required.")
            return
            
        self.is_running = True
        self._update_status("RUNNING", '#00ff00')
        self._log_message("Program started", "INFO")
        
        # Simulate robot movement
        self.robot.start()
        
    def _pause_program(self):
        """Pause the robot program."""
        if self.is_running:
            self.is_running = False
            self._update_status("PAUSED", '#ffaa00')
            self._log_message("Program paused", "WARNING")
            self.robot.pause()
            
    def _stop_program(self):
        """Stop the robot program."""
        self.is_running = False
        self._update_status("STOPPED", '#ff5500')
        self._log_message("Program stopped", "WARNING")
        self.robot.stop()
        
    def _emergency_stop(self):
        """Trigger emergency stop."""
        self.emergency_stop = True
        self.is_running = False
        self._update_status("⚠ E-STOP ⚠", '#ff0000')
        self._log_message("EMERGENCY STOP ACTIVATED!", "ERROR")
        self.robot.emergency_stop()
        
        # Flash the status label
        self.root.after(500, lambda: self._flash_estop(5))
        
    def _flash_estop(self, count):
        """Flash the E-stop status."""
        if count > 0 and self.emergency_stop:
            current_color = self.status_label.cget('foreground')
            new_color = '#ff0000' if current_color == '#aa0000' else '#aa0000'
            self.status_label.configure(foreground=new_color)
            self.root.after(500, lambda: self._flash_estop(count - 1))
            
    def _reset_position(self):
        """Reset joint positions to zero."""
        if self.emergency_stop:
            messagebox.showerror("Error", "Emergency stop active! Reset required.")
            return
            
        for var in self.joint_vars:
            var.set(0.0)
            
        self._log_message("Position reset to zero", "INFO")
        self._update_display()
        
    def _home_robot(self):
        """Move robot to home position."""
        if self.emergency_stop:
            messagebox.showerror("Error", "Emergency stop active! Reset required.")
            return
            
        self._log_message("Moving to home position...", "INFO")
        self.robot.home()
        self._update_status("HOMING", '#5555ff')
        
        # Simulate homing delay
        self.root.after(2000, self._complete_home)
        
    def _complete_home(self):
        """Complete homing sequence."""
        self._update_status("READY", '#00ff00')
        self._log_message("Homing complete", "INFO")
        
        # Reset all joints to 0
        for var in self.joint_vars:
            var.set(0.0)
        self._update_display()
        
    def _move_to_position(self):
        """Move robot to specified TCP position."""
        if self.emergency_stop:
            messagebox.showerror("Error", "Emergency stop active! Reset required.")
            return
            
        try:
            coords = {k: v.get() for k, v in self.coord_vars.items()}
            self._log_message(f"Moving to position: X={coords['x']:.1f}, Y={coords['y']:.1f}, Z={coords['z']:.1f}", "INFO")
            self.robot.move_to(coords)
        except Exception as e:
            messagebox.showerror("Error", f"Invalid position: {e}")
            self._log_message(f"Position error: {e}", "ERROR")
            
    def _load_preset(self, angles):
        """Load a preset position."""
        if self.emergency_stop:
            messagebox.showerror("Error", "Emergency stop active! Reset required.")
            return
            
        for i, angle in enumerate(angles):
            self.joint_vars[i].set(angle)
            
        self._log_message(f"Loaded preset: {angles}", "INFO")
        self._update_display()
        
    # === File Operations ===
    
    def _save_program(self):
        """Save current program to file."""
        from tkinter import filedialog
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            self.robot.save_program(filename, self.joint_vars)
            self._log_message(f"Program saved to {filename}", "INFO")
            
    def _load_program(self):
        """Load program from file."""
        from tkinter import filedialog
        filename = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            try:
                angles = self.robot.load_program(filename)
                for i, angle in enumerate(angles):
                    self.joint_vars[i].set(angle)
                self._log_message(f"Program loaded from {filename}", "INFO")
                self._update_display()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load program: {e}")
                
    def _show_about(self):
        """Show about dialog."""
        messagebox.showinfo(
            "About Robot Control GUI",
            "Robot Control GUI Demo\n\n"
            "A graphical interface for controlling\n"
            "collaborative robot arms.\n\n"
            "Created by: Sandeep\n"
            "Purpose: Work sample for Technoaccord Inc"
        )


def main():
    """Main entry point."""
    root = tk.Tk()
    app = RobotControlGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
