#!/usr/bin/env python3
"""
Robot Controller Module
Simulates a collaborative robot controller for Hans Robot brand.

This module provides:
- Joint control and kinematics simulation
- TCP (Tool Center Point) position calculation
- Program save/load functionality
- Safety features (emergency stop, speed limits)
"""

import json
import math
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from enum import Enum


class RobotState(Enum):
    """Robot operational states."""
    IDLE = "IDLE"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    STOPPED = "STOPPED"
    E_STOP = "EMERGENCY_STOP"
    HOMING = "HOMING"
    ERROR = "ERROR"


@dataclass
class JointLimits:
    """Joint angle limits in degrees."""
    min: float
    max: float
    max_speed: float  # degrees per second


@dataclass
class RobotConfiguration:
    """Robot arm configuration parameters."""
    # Link lengths in mm (typical 6-axis robot)
    base_height: float = 400.0
    shoulder_length: float = 600.0
    elbow_length: float = 500.0
    wrist_length: float = 100.0
    
    # Joint limits (degrees)
    joint_limits: Tuple[JointLimits, ...] = (
        JointLimits(-180, 180, 180),   # Joint 1 (Base)
        JointLimits(-135, 135, 180),   # Joint 2 (Shoulder)
        JointLimits(-150, 150, 180),   # Joint 3 (Elbow)
        JointLimits(-180, 180, 360),   # Joint 4 (Wrist 1)
        JointLimits(-180, 180, 360),   # Joint 5 (Wrist 2)
        JointLimits(-180, 180, 360),   # Joint 6 (Wrist 3)
    )


class RobotController:
    """
    Simulated robot controller for Hans collaborative robot.
    
    Provides:
    - Joint-level control
    - Forward kinematics for TCP position
    - Safety monitoring
    - Program management
    """
    
    def __init__(self, config: Optional[RobotConfiguration] = None):
        """Initialize the robot controller."""
        self.config = config or RobotConfiguration()
        self.joint_angles: List[float] = [0.0] * 6
        self.speed: float = 50.0  # Percentage
        self.state: RobotState = RobotState.IDLE
        self.target_position: Optional[Dict[str, float]] = None
        
        # Safety flags
        self._e_stop_active: bool = False
        self._within_safety_zone: bool = True
        
    # === Joint Control ===
    
    def set_joint(self, joint_index: int, angle: float) -> bool:
        """
        Set a joint angle with safety checks.
        
        Args:
            joint_index: Joint number (0-5)
            angle: Target angle in degrees
            
        Returns:
            True if successful, False if out of limits
        """
        if not 0 <= joint_index < 6:
            raise ValueError(f"Invalid joint index: {joint_index}")
            
        if self._e_stop_active:
            return False
            
        limits = self.config.joint_limits[joint_index]
        
        # Clamp to limits
        clamped_angle = max(limits.min, min(limits.max, angle))
        self.joint_angles[joint_index] = clamped_angle
        
        return abs(angle - clamped_angle) < 0.01  # Return True if not clamped
        
    def set_all_joints(self, angles: List[float]) -> bool:
        """
        Set all joint angles simultaneously.
        
        Args:
            angles: List of 6 joint angles in degrees
            
        Returns:
            True if all joints set successfully
        """
        if len(angles) != 6:
            raise ValueError("Must provide exactly 6 joint angles")
            
        if self._e_stop_active:
            return False
            
        for i, angle in enumerate(angles):
            self.set_joint(i, angle)
            
        return True
        
    def get_joint_angles(self) -> List[float]:
        """Get current joint angles."""
        return self.joint_angles.copy()
        
    # === TCP Position (Forward Kinematics) ===
    
    def get_tcp_position(self) -> Dict[str, float]:
        """
        Calculate TCP position using forward kinematics.
        
        Returns:
            Dictionary with X, Y, Z position and RX, RY, RZ orientation
        """
        # Simplified forward kinematics calculation
        # In production, use proper DH parameters or URDF model
        
        j1, j2, j3, j4, j5, j6 = [math.radians(a) for a in self.joint_angles]
        
        # Link lengths
        d1 = self.config.base_height
        a2 = self.config.shoulder_length
        a3 = self.config.elbow_length
        d6 = self.config.wrist_length
        
        # Calculate position using geometric approach
        # This is a simplified model - real robots need full DH transformation
        
        # Wrist center position
        c1 = math.cos(j1)
        s1 = math.sin(j1)
        c2 = math.cos(j2)
        s2 = math.sin(j2)
        c23 = math.cos(j2 + j3)
        s23 = math.sin(j2 + j3)
        
        # TCP position
        x = (a2 * c2 + a3 * c23) * c1
        y = (a2 * c2 + a3 * c23) * s1
        z = d1 + a2 * s2 + a3 * s23
        
        # Orientation (simplified)
        rx = math.degrees(j4)
        ry = math.degrees(j5)
        rz = math.degrees(j6 + j1)  # Combined rotation
        
        return {
            'x': round(x, 2),
            'y': round(y, 2),
            'z': round(z, 2),
            'rx': round(rx, 2),
            'ry': round(ry, 2),
            'rz': round(rz, 2)
        }
        
    def move_to(self, position: Dict[str, float]) -> bool:
        """
        Move robot to specified TCP position.
        
        Note: This is a simulation. Real implementation would use
        inverse kinematics to calculate joint angles.
        
        Args:
            position: Dictionary with x, y, z, rx, ry, rz values
            
        Returns:
            True if movement initiated successfully
        """
        if self._e_stop_active:
            raise RuntimeError("Emergency stop active")
            
        required_keys = ['x', 'y', 'z', 'rx', 'ry', 'rz']
        if not all(k in position for k in required_keys):
            raise ValueError("Position must contain x, y, z, rx, ry, rz")
            
        # Check workspace boundaries
        self._check_workspace_bounds(position)
        
        self.target_position = position
        self.state = RobotState.RUNNING
        
        return True
        
    def _check_workspace_bounds(self, position: Dict[str, float]) -> bool:
        """
        Check if position is within robot workspace.
        
        Args:
            position: TCP position dictionary
            
        Returns:
            True if within bounds
            
        Raises:
            ValueError: If position is outside workspace
        """
        x, y, z = position['x'], position['y'], position['z']
        
        # Calculate distance from base
        distance = math.sqrt(x**2 + y**2)
        
        # Check reach (simplified)
        max_reach = self.config.shoulder_length + self.config.elbow_length
        min_reach = 100  # Minimum reach
        
        if distance > max_reach:
            raise ValueError(f"Position out of reach: {distance:.1f}mm > {max_reach}mm")
        if distance < min_reach:
            raise ValueError(f"Position too close to base: {distance:.1f}mm < {min_reach}mm")
        if z < 0:
            raise ValueError(f"Position below floor: Z={z:.1f}mm")
            
        self._within_safety_zone = True
        return True
        
    # === Speed Control ===
    
    def set_speed(self, speed_percent: float) -> None:
        """
        Set robot movement speed.
        
        Args:
            speed_percent: Speed as percentage (10-100)
        """
        self.speed = max(10.0, min(100.0, speed_percent))
        
    def get_speed(self) -> float:
        """Get current speed setting."""
        return self.speed
        
    # === State Control ===
    
    def start(self) -> None:
        """Start robot program execution."""
        if self._e_stop_active:
            raise RuntimeError("Cannot start: Emergency stop active")
        self.state = RobotState.RUNNING
        
    def pause(self) -> None:
        """Pause robot program execution."""
        if self.state == RobotState.RUNNING:
            self.state = RobotState.PAUSED
            
    def stop(self) -> None:
        """Stop robot program execution."""
        self.state = RobotState.STOPPED
        self.target_position = None
        
    def emergency_stop(self) -> None:
        """
        Trigger emergency stop.
        Immediately halts all motion and locks the robot.
        """
        self._e_stop_active = True
        self.state = RobotState.E_STOP
        self.target_position = None
        
    def reset_emergency_stop(self) -> None:
        """Reset emergency stop (requires physical confirmation in real robot)."""
        self._e_stop_active = False
        self.state = RobotState.IDLE
        
    def home(self) -> None:
        """Move robot to home position (all joints at 0)."""
        if self._e_stop_active:
            raise RuntimeError("Cannot home: Emergency stop active")
        self.state = RobotState.HOMING
        self.joint_angles = [0.0] * 6
        
    # === Program Management ===
    
    def save_program(self, filename: str, joint_vars: List) -> None:
        """
        Save current program to file.
        
        Args:
            filename: Output file path
            joint_vars: List of Tkinter variables containing joint angles
        """
        program_data = {
            'name': 'Hans Robot Program',
            'version': '1.0',
            'joints': [var.get() for var in joint_vars],
            'speed': self.speed,
            'description': 'Robot control program for painting/sandblasting'
        }
        
        with open(filename, 'w') as f:
            json.dump(program_data, f, indent=2)
            
    def load_program(self, filename: str) -> List[float]:
        """
        Load program from file.
        
        Args:
            filename: Input file path
            
        Returns:
            List of joint angles
        """
        with open(filename, 'r') as f:
            program_data = json.load(f)
            
        return program_data.get('joints', [0.0] * 6)
        
    # === Utility Methods ===
    
    def get_state(self) -> RobotState:
        """Get current robot state."""
        return self.state
        
    def is_ready(self) -> bool:
        """Check if robot is ready for operation."""
        return (self.state == RobotState.IDLE or 
                self.state == RobotState.RUNNING) and not self._e_stop_active
                
    def __str__(self) -> str:
        """String representation of robot status."""
        return (
            f"Hans Robot Controller\n"
            f"State: {self.state.value}\n"
            f"Joints: {[f'{a:.1f}°' for a in self.joint_angles]}\n"
            f"TCP: {self.get_tcp_position()}\n"
            f"Speed: {self.speed}%"
        )


# === Example Usage ===

if __name__ == "__main__":
    # Create robot controller
    robot = RobotController()
    
    # Set some joint angles
    robot.set_all_joints([0, 45, 90, 0, 45, 0])
    
    # Get TCP position
    position = robot.get_tcp_position()
    print("TCP Position:", position)
    
    # Print robot status
    print(robot)
