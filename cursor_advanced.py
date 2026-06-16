"""
Advanced Custom Cursor with Real-Time Screen Overlay
- Renders cursor directly on screen using tkinter overlay
- Smooth animation and color transitions
- Full Windows integration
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

class AdvancedCursorSystem:
    """Advanced system with screen overlay for true custom cursor"""
    
    def __init__(self):
        self.mouse_controller = mouse.Controller()
        self.current_x = 0
        self.current_y = 0
        self.running = True
        self.animation_frame = 0
        self.cursor_size = 40
        
        # Create overlay windows for each monitor
        self.overlay_windows = []
        self.photo_images = []
        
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
        self.create_overlay_windows()
    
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
    
    def create_overlay_windows(self):
        """Create transparent overlay windows for rendering cursor"""
        try:
            with mss() as sct:
                monitors = sct.monitors[1:]  # Skip the virtual combined monitor
                
            for idx, monitor in enumerate(monitors):
                window = tk.Tk()
                window.attributes('-topmost', True)
                window.attributes('-alpha', 0.95)
                window.attributes('-transparentcolor', 'black')
                window.overrideredirect(True)
                
                # Set window size and position
                width = self.cursor_size + 10
                height = self.cursor_size + 10
                window.geometry(f"{width}x{height}+{monitor['left']}+{monitor['top']}")
                
                # Create canvas
                canvas = tk.Canvas(
                    window,
                    width=width,
                    height=height,
                    bg='black',
                    highlightthickness=0
                )
                canvas.pack()
                
                self.overlay_windows.append({
                    'window': window,
                    'canvas': canvas,
                    'monitor': monitor
                })
                
                # Start window update thread
                threading.Thread(
                    target=self.update_overlay_window,
                    args=(idx,),
                    daemon=True
                ).start()
                
            print(f"✅ Created {len(self.overlay_windows)} overlay window(s)")
        except Exception as e:
            print(f"❌ Overlay creation error: {e}")
    
    def get_pixel_color(self, x, y):
        """Get color at specific screen position using mss"""
        try:
            with mss() as sct:
                # Sample small area around cursor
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
    
    def create_triangular_cursor_image(self, color, size):
        """Create triangular cursor image"""
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        center_x = size // 2
        center_y = size // 2
        radius = size // 2 - 3
        
        # Rotate triangle based on animation frame
        angle_offset = (self.animation_frame * 6) % 360
        
        # Calculate triangle points
        points = []
        for i in range(3):
            angle = math.radians(i * 120 + angle_offset)
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            points.append((x, y))
        
        # Draw main triangle
        draw.polygon(points, fill=(*color, 255), outline=(255, 255, 255, 220), width=2)
        
        # Add glowing effect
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
        
        # Add center dot
        dot_color = (255, 255, 255, 200)
        dot_radius = 2
        draw.ellipse(
            [center_x - dot_radius, center_y - dot_radius,
             center_x + dot_radius, center_y + dot_radius],
            fill=dot_color
        )
        
        return img
    
    def on_mouse_move(self, x, y):
        """Mouse move callback"""
        self.current_x = x
        self.current_y = y
    
    def update_overlay_window(self, window_idx):
        """Update overlay window in real-time"""
        overlay = self.overlay_windows[window_idx]
        frame_count = 0
        
        while self.running:
            try:
                # Get background color
                bg_color = self.get_pixel_color(self.current_x, self.current_y)
                
                # Determine cursor color
                if self.is_dark_background(bg_color):
                    cursor_color = (255, 255, 255)  # White on dark
                else:
                    color_idx = frame_count % len(self.color_palette)
                    cursor_color = self.color_palette[color_idx]
                
                # Update animation
                self.animation_frame = (frame_count // 2) % 360
                
                # Create cursor image
                cursor_img = self.create_triangular_cursor_image(
                    cursor_color,
                    self.cursor_size
                )
                
                # Convert to PhotoImage for tkinter
                photo = ImageTk.PhotoImage(cursor_img)
                
                # Update canvas
                canvas = overlay['canvas']
                canvas.delete('all')
                canvas.create_image(
                    self.cursor_size // 2,
                    self.cursor_size // 2,
                    image=photo
                )
                
                # Store reference to prevent garbage collection
                self.photo_images.append(photo)
                if len(self.photo_images) > 30:
                    self.photo_images.pop(0)
                
                # Position overlay window
                x_offset = 10
                y_offset = 10
                overlay['window'].geometry(
                    f"{self.cursor_size + 20}x{self.cursor_size + 20}"
                    f"+{self.current_x - x_offset}+{self.current_y - y_offset}"
                )
                overlay['window'].update()
                
                frame_count += 1
                time.sleep(0.016)  # ~60 FPS
                
            except Exception as e:
                print(f"Update error: {e}")
                time.sleep(0.05)
    
    def start(self):
        """Start the advanced cursor system"""
        print("""
╔═══════════════════════════════════════════════════════╗
║  🌈 ADVANCED ANIMATED TRIANGULAR CURSOR SYSTEM 🌈   ║
║  • Real-time screen overlay rendering                ║
║  • Adaptive multicolor animation                      ║
║  • Intelligent background detection                   ║
╚═══════════════════════════════════════════════════════╝
        """)
        
        print("📍 Starting mouse listener...")
        listener = mouse.Listener(on_move=self.on_mouse_move)
        listener.start()
        
        print("🎨 Rendering cursor overlays...")
        print("⌨️  Press Ctrl+C to exit\n")
        
        try:
            # Keep main thread alive and update overlay positions
            while self.running:
                time.sleep(0.1)
                for overlay in self.overlay_windows:
                    try:
                        overlay['window'].update_idletasks()
                    except:
                        pass
        except KeyboardInterrupt:
            self.stop()
    
    def stop(self):
        """Stop the system"""
        print("\n\n🛑 Shutting down Advanced Cursor System...")
        self.running = False
        
        # Destroy overlay windows
        for overlay in self.overlay_windows:
            try:
                overlay['window'].quit()
                overlay['window'].destroy()
            except:
                pass
        
        self.show_system_cursor()
        print("✅ System cursor restored")
        print("👋 Goodbye!")


def main():
    try:
        cursor_system = AdvancedCursorSystem()
        cursor_system.start()
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        print("\n💡 Make sure all dependencies are installed:")
        print("   pip install -r requirements.txt")


if __name__ == "__main__":
    main()
