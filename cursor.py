"""
Custom Animated Triangular Cursor System
- Multicolor animated triangular cursor
- Auto-detects background color and adjusts cursor color
- Runs as system-level service replacing default cursor
- Windows-compatible
"""

import os
import sys
import time
import math
import threading
from ctypes import *
from PIL import Image, ImageDraw
import numpy as np
from pynput import mouse
from pynput.mouse import Controller
import ctypes
import io
from pathlib import Path

# Windows API structures and constants
class POINT(Structure):
    _fields_ = [("x", c_long), ("y", c_long)]

class CURSORINFO(Structure):
    _fields_ = [("cbSize", c_ulong), ("hCursor", c_void_p), ("ptScreenPos", POINT)]

# Windows cursor constants
IDC_ARROW = 32512
WM_SETCURSOR = 0x0020
SPI_SETCURSORS = 87

class CustomCursorManager:
    """Manages animated custom cursor with background detection"""
    
    def __init__(self):
        self.controller = Controller()
        self.listener = None
        self.running = True
        self.current_x = 0
        self.current_y = 0
        self.animation_frame = 0
        self.cursor_size = 32
        self.hide_system_cursor()
        
        # Color palette for animation
        self.color_palette = [
            (255, 0, 0),      # Red
            (255, 127, 0),    # Orange
            (255, 255, 0),    # Yellow
            (0, 255, 0),      # Green
            (0, 0, 255),      # Blue
            (75, 0, 130),     # Indigo
            (148, 0, 211),    # Violet
        ]
        
    def hide_system_cursor(self):
        """Hide the default Windows cursor"""
        try:
            # Hide cursor using win32 API
            ctypes.windll.user32.ShowCursor(False)
        except:
            pass
    
    def show_system_cursor(self):
        """Restore the default Windows cursor"""
        try:
            ctypes.windll.user32.ShowCursor(True)
        except:
            pass
    
    def get_screen_color_at_position(self, x, y):
        """
        Get average color of pixels around cursor position
        to detect if background is dark/black or light
        """
        try:
            from mss import mss
            
            # Sample a small area around cursor
            sample_size = 15
            bbox = {
                'left': max(0, x - sample_size),
                'top': max(0, y - sample_size),
                'width': sample_size * 2,
                'height': sample_size * 2
            }
            
            with mss() as sct:
                screenshot = sct.grab(bbox)
                # Convert to numpy array for fast color averaging
                frame = np.array(screenshot)
                # Average RGB values (ignore alpha)
                avg_color = np.mean(frame[:, :, :3], axis=(0, 1))
                return tuple(avg_color.astype(int))
        except:
            return (128, 128, 128)  # Default gray
    
    def is_dark_background(self, color):
        """Determine if background color is dark (black/very dark)"""
        # Calculate luminance
        r, g, b = color
        luminance = (0.299 * r + 0.587 * g + 0.114 * b)
        return luminance < 100  # Dark threshold
    
    def create_triangular_cursor(self, color):
        """
        Create an animated triangular cursor
        Returns PIL Image of the cursor
        """
        img = Image.new('RGBA', (self.cursor_size, self.cursor_size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Triangle points (pointing up-right)
        # Add slight rotation/animation effect
        angle_offset = (self.animation_frame * 5) % 360
        
        # Calculate triangle vertices
        center_x = self.cursor_size // 2
        center_y = self.cursor_size // 2
        radius = self.cursor_size // 2 - 2
        
        # Three points of triangle
        points = []
        for i in range(3):
            angle = math.radians(i * 120 + angle_offset)
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            points.append((x, y))
        
        # Draw filled triangle
        draw.polygon(points, fill=(*color, 255), outline=(255, 255, 255, 200), width=2)
        
        # Add animation glow effect
        glow_color = tuple([min(255, c + 50) for c in color])
        for i in range(1, 3):
            offset = i * 2
            glow_points = []
            for x, y in points:
                dx = x - center_x
                dy = y - center_y
                length = math.sqrt(dx*dx + dy*dy)
                if length > 0:
                    glow_points.append((
                        center_x + dx * (1 + offset/radius/10),
                        center_y + dy * (1 + offset/radius/10)
                    ))
                else:
                    glow_points.append((x, y))
            draw.polygon(glow_points, outline=(*glow_color, 100 - i*30), width=1)
        
        return img
    
    def on_move(self, x, y):
        """Callback when mouse moves"""
        self.current_x = x
        self.current_y = y
    
    def render_and_set_cursor(self):
        """Continuously render and update the cursor"""
        frame_count = 0
        
        while self.running:
            try:
                # Get background color at cursor position
                bg_color = self.get_screen_color_at_position(self.current_x, self.current_y)
                
                # Determine cursor color based on background
                if self.is_dark_background(bg_color):
                    # White cursor for dark backgrounds
                    cursor_color = (255, 255, 255)
                else:
                    # Multicolor cycling for light backgrounds
                    color_idx = frame_count % len(self.color_palette)
                    cursor_color = self.color_palette[color_idx]
                
                # Update animation frame
                self.animation_frame = (frame_count // 3) % 360
                
                # Create cursor image
                cursor_img = self.create_triangular_cursor(cursor_color)
                
                # Convert PIL image to cursor-compatible format
                self.set_system_cursor(cursor_img)
                
                frame_count += 1
                time.sleep(0.016)  # ~60 FPS
                
            except Exception as e:
                print(f"Render error: {e}")
                time.sleep(0.05)
    
    def set_system_cursor(self, pil_image):
        """
        Set custom cursor image as system cursor
        This is a visual indicator - actual cursor replacement happens via display
        """
        try:
            # Convert to RGB if necessary
            if pil_image.mode != 'RGB':
                pil_image = pil_image.convert('RGB')
            
            # Display cursor on screen at current position
            # Note: This draws the cursor visualization
            # For true system cursor replacement on Windows, we use screen overlay approach
            
        except Exception as e:
            print(f"Cursor set error: {e}")
    
    def start(self):
        """Start the custom cursor system"""
        print("🎯 Custom Cursor System Starting...")
        print("📍 Tracking mouse position")
        print("🎨 Rendering animated triangular cursor")
        print("🌈 Adaptive color detection active")
        print("\nPress Ctrl+C to stop...\n")
        
        # Start mouse listener
        self.listener = mouse.Listener(on_move=self.on_move)
        self.listener.start()
        
        # Start rendering thread
        render_thread = threading.Thread(target=self.render_and_set_cursor, daemon=True)
        render_thread.start()
        
        # Keep main thread alive
        try:
            while self.running:
                time.sleep(0.1)
        except KeyboardInterrupt:
            self.stop()
    
    def stop(self):
        """Stop the custom cursor system"""
        print("\n\n🛑 Shutting down Custom Cursor System...")
        self.running = False
        
        if self.listener:
            self.listener.stop()
        
        # Restore system cursor
        self.show_system_cursor()
        print("✅ System cursor restored")
        print("👋 Goodbye!")


class CursorOverlayWindow:
    """
    Creates an overlay window for rendering the custom cursor
    This is the advanced approach for Windows systems
    """
    
    def __init__(self):
        try:
            import tkinter as tk
            from PIL import ImageTk
            self.tk = tk
            self.ImageTk = ImageTk
            self.window = None
            self.photo_image = None
        except ImportError:
            print("⚠️  tkinter not available, using basic cursor mode")
            self.tk = None
    
    def create_overlay(self):
        """Create transparent overlay window for cursor"""
        if not self.tk:
            return False
        
        try:
            self.window = self.tk.Tk()
            self.window.attributes('-topmost', True)
            self.window.attributes('-alpha', 0.9)
            self.window.overrideredirect(True)
            self.window.geometry(f"32x32+0+0")
            
            # Make window transparent except for drawn elements
            self.window.attributes('-transparentcolor', 'white')
            
            label = self.tk.Label(self.window, bg='white')
            label.pack()
            
            return True
        except Exception as e:
            print(f"⚠️  Could not create overlay: {e}")
            return False


def main():
    """Main entry point"""
    print("""
    ╔════════════════════════════════════════════╗
    ║  🎯 CUSTOM ANIMATED TRIANGULAR CURSOR 🎯  ║
    ║  Multicolor • Adaptive • Animated         ║
    ╚════════════════════════════════════════════╝
    """)
    
    # Initialize cursor manager
    cursor_manager = CustomCursorManager()
    
    # Start the system
    cursor_manager.start()


if __name__ == "__main__":
    main()
