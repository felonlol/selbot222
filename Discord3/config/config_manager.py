"""
Enhanced configuration management with environment variable support.
"""
import os
import json
import logging
from typing import Dict, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

class ConfigManager:
    """Centralized configuration management."""
    
    def __init__(self, config_file: Optional[str] = None):
        self.config_file = config_file or "config/config.json"
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file and environment variables."""
        # Default configuration
        config = {
            "bot": {
                "prefix": os.getenv("BOT_PREFIX", "/"),
                "debug_mode": os.getenv("DEBUG_MODE", "false").lower() == "true",
                "log_level": os.getenv("LOG_LEVEL", "INFO"),
            },
            "delays": {
                "purge_delay_ms": int(os.getenv("PURGE_DELAY_MS", "500")),
                "repeat_delay_ms": int(os.getenv("REPEAT_DELAY_MS", "500")),
                "mention_delay_ms": int(os.getenv("MENTION_DELAY_MS", "500")),
                "reaction_delay_ms": int(os.getenv("REACTION_DELAY_MS", "500")),
                "remote_check_interval_s": float(os.getenv("REMOTE_CHECK_INTERVAL_S", "1.5")),
                "autoreact_check_interval_s": float(os.getenv("AUTOREACT_CHECK_INTERVAL_S", "2.0")),
                "typing_speed": float(os.getenv("TYPING_SPEED", "0.01")),
            },
            "paths": {
                "crash_log_file": os.getenv("CRASH_LOG_FILE", "logs/crash_log.txt"),
                "config_file": os.getenv("CONFIG_FILE", "config/config.json"),
                "token_file": os.getenv("TOKEN_FILE", "data/token.txt"),
                "recipient_file": os.getenv("RECIPIENT_FILE", "data/recipient_id.txt"),
            },
            "security": {
                "enable_token_encryption": os.getenv("ENABLE_TOKEN_ENCRYPTION", "true").lower() == "true",
                "auto_backup_config": os.getenv("AUTO_BACKUP_CONFIG", "true").lower() == "true",
            },
            "discord": {
                "token": os.getenv("DISCORD_TOKEN"),
                "recipient_id": os.getenv("RECIPIENT_ID"),
            }
        }
        
        # Try to load from file if it exists
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    file_config = json.load(f)
                    config.update(file_config)
                logger.info(f"Configuration loaded from {self.config_file}")
            except Exception as e:
                logger.warning(f"Failed to load config file {self.config_file}: {e}")
        
        return config
    
    def save_config(self) -> bool:
        """Save current configuration to file."""
        try:
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            logger.info(f"Configuration saved to {self.config_file}")
            return True
        except Exception as e:
            logger.error(f"Failed to save config file {self.config_file}: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value using dot notation."""
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value
    
    def set(self, key: str, value: Any) -> None:
        """Set configuration value using dot notation."""
        keys = key.split('.')
        config = self.config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
    
    def update(self, updates: Dict[str, Any]) -> None:
        """Update configuration with dictionary."""
        def deep_update(base_dict, update_dict):
            for key, value in update_dict.items():
                if isinstance(value, dict) and key in base_dict and isinstance(base_dict[key], dict):
                    deep_update(base_dict[key], value)
                else:
                    base_dict[key] = value
        
        deep_update(self.config, updates)

# Global config instance
config_manager = ConfigManager()

# Backward compatibility
DEFAULT_CONFIG = {
    "purge_delay_ms": config_manager.get("delays.purge_delay_ms", 500),
    "repeat_delay_ms": config_manager.get("delays.repeat_delay_ms", 500),
    "mention_delay_ms": config_manager.get("delays.mention_delay_ms", 500),
    "reaction_delay_ms": config_manager.get("delays.reaction_delay_ms", 500),
    "remote_check_interval_s": config_manager.get("delays.remote_check_interval_s", 1.5),
    "autoreact_check_interval_s": config_manager.get("delays.autoreact_check_interval_s", 2.0),
    "typing_speed": config_manager.get("delays.typing_speed", 0.01),
}
