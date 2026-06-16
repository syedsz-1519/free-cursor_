"""
Stable Custom Cursor System with Overlay Rendering
- Fixed tkinter threading issues
- Reliable screen overlay rendering
- Smooth multicolor animation
"""

import os
import sys
import time
import math
import threading
from PIL import Image, ImageDraw, ImageTk
import numpy as np
from pynput import mouse
import tkinter as tk
from mss import mss
import ctypes

class StableCursorSystem:
    """Stable custom cursor with proper tkinter integration"""
    
    def __init__(self):
        self.mouse_controller = mouse.Controller()
        self.current_x = 0
        self.current_y = 0
        self.running = True
        self.animation_frame = 0
        self.cursor_size = 40
        self.last_x = 0
        self.last_y = 0
        self.moved = True
        
        # Color palette
        self.color_palette = [
            (255, 0, 100),      # Hot Pink
            (255, 50, 0),       # Orange-Red
            (255, 150, 0),      # Orange
            (255, 255, 0),      # Yellow
            (100, 255, 0),      # Lime
            (0, 255, 100),      # Green-Cyan
            (0, 255, 255),      # Cyan
            (0, 150, 255),      # Sky Blue
            (50, 100, 255),     # Blue
            (150, 0, 255),      # Purple
            (255, 0, 200),      # Magenta
        ]
        
        self.hide_system_cursor()
        self.window = None
        self.canvas = None
        self.photo_image = None
        self.frame_count = 0
    
    def hide_system_cursor(self):
        """Hide default cursor"""
        try:
            ctypes.windll.user32.ShowCursor(False)
        except:
            pass
    
    def show_system_cursor(self):
        """Show default cursor"""
        try:
            ctypes.windll.user32.ShowCursor(True)
        except:
            pass
    
    def create_overlay_window(self):
        """Create main overlay window"""
        self.window = tk.Tk()
        self.window.attributes('-topmost', True)
        self.window.attributes('-alpha', 0.95)
        self.window.attributes('-transparentcolor', 'black')
        self.window.overrideredirect(True)
        
        width = self.cursor_size + 20
        height = self.cursor_size + 20
        self.window.geometry(f"{width}x{height}+0+0")
        
        self.canvas = tk.Canvas(
            self.window,
            width=width,
            height=height,
            bg='black',
            highlightthickness=0
        )
        self.canvas.pack()
    
    def get_pixel_color(self, x, y):
        """Get color at screen position"""
        try:
            with mss() as sct:
                sample_size = 20
                monitor = {
                    'left': max(0, x - sample_size),
                    'top': max(0, y - sample_size),
                    'width': sample_size * 2,
                    'height': sample_size * 2
                }
                
                screenshot = sct.grab(monitor)
                frame = np.array(screenshot)
                avg_color = np.mean(frame[:, :, :3], axis=(0, 1))
                return tuple(avg_color.astype(int))
        except:
            return (128, 128, 128)
    
    def is_dark_background(self, color):
        """Check if background is dark"""
        r, g, b = color
        luminance = (0.299 * r + 0.587 * g + 0.114 * b)
        return luminance < 120
    
    def create_triangular_cursor(self, color):
        """Create animated triangular cursor image"""
        img = Image.new('RGBA', (self.cursor_size, self.cursor_size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        center_x = self.cursor_size // 2
        center_y = self.cursor_size // 2
        radius = self.cursor_size // 2 - 3
        
        angle_offset = (self.animation_frame * 6) % 360
        
        # Triangle points
        points = []
        for i in range(3):
            angle = math.radians(i * 120 + angle_offset)
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            points.append((x, y))
        
        # Main triangle
        draw.polygon(points, fill=(*color, 255), outline=(255, 255, 255, 220), width=2)
        
        # Glow effect
        for glow_layer in range(1, 4):
            alpha = int(200 - glow_layer * 50)
            glow_color = tuple([min(255, c + 40) for c in color] + [alpha])
            
            glow_points = []
            for x, y in points:
                dx = x - center_x
                dy = y - center_y
                length = math.sqrt(dx*dx + dy*dy) or 1
                scale = 1 + glow_layer * 0.15
                glow_points.append((
                    center_x + dx * scale,
                    center_y + dy * scale
                ))
            
            draw.polygon(glow_points, outline=glow_color, width=1)
        
        # Center dot
        dot_radius = 2
        draw.ellipse(
            [center_x - dot_radius, center_y - dot_radius,
             center_x + dot_radius, center_y + dot_radius],
            fill=(255, 255, 255, 200)
        )
        
        return img
    
    def on_mouse_move(self, x, y):
        """Mouse move callback"""
        self.current_x = x
        self.current_y = y
        if x != self.last_x or y != self.last_y:
            self.moved = True
            self.last_x = x
            self.last_y = y
    
    def update_cursor_display(self):
        """Update cursor display (called from main tkinter loop)"""
        if not self.running:
            return
        
        try:
            # Get background color
            bg_color = self.get_pixel_color(self.current_x, self.current_y)
            
            # Determine cursor color
            if self.is_dark_background(bg_color):
                cursor_color = (255, 255, 255)  # White on dark
            else:
                color_idx = self.frame_count % len(self.color_palette)
                cursor_color = self.color_palette[color_idx]
            
            # Update animation
            self.animation_frame = (self.frame_count // 2) % 360
            
            # Create cursor image
            cursor_img = self.create_triangular_cursor(cursor_color)
            photo = ImageTk.PhotoImage(cursor_img)
            self.photo_image = photo
            
            # Update canvas
            self.canvas.delete('all')
            self.canvas.create_image(
                self.cursor_size // 2 + 10,
                self.cursor_size // 2 + 10,
                image=photo
            )
            
            # Position window
            x_offset = 10
            y_offset = 10
            self.window.geometry(
                f"{self.cursor_size + 20}x{self.cursor_size + 20}"
                f"+{self.current_x - x_offset}+{self.current_y - y_offset}"
            )
            
            self.frame_count += 1
            
        except Exception as e:
            print(f"Display error: {e}")
        
        # Schedule next update
        self.window.after(16, self.update_cursor_display)  # ~60 FPS
    
    def start(self):
        """Start the cursor system"""
        print("""
╔═══════════════════════════════════════════════════════╗
║  🌈 ANIMATED TRIANGULAR CURSOR SYSTEM 🌈             ║
║  • Smooth screen overlay rendering                    ║
║  • Adaptive multicolor animation                      ║
║  • Background-aware color adjustment                  ║
╚═══════════════════════════════════════════════════════╝
        """)
        
        print("🎨 Creating overlay window...")
        self.create_overlay_window()
        
        print("📍 Starting mouse listener...")
        listener = mouse.Listener(on_move=self.on_mouse_move)
        listener.start()
        
        print("✅ System ready!")
        print("⌨️  Press Ctrl+C to exit\n")
        
        # Start update loop
        self.window.after(16, self.update_cursor_display)
        
        try:
            self.window.mainloop()
        except KeyboardInterrupt:
            self.stop()
    
    def stop(self):
        """Stop the system"""
        print("\n\n🛑 Shutting down...")
        self.running = False
        
        try:
            self.window.quit()
            self.window.destroy()
        except:
            pass
        
        self.show_system_cursor()
        print("✅ System cursor restored")
        print("👋 Goodbye!")


def main():
    try:
        cursor_system = StableCursorSystem()
        cursor_system.start()
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
