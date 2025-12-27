"""
Logging and history management module.
Provides structured logging and tracks interaction history to prevent duplicates.
"""
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import config

def setup_logger(name: str = "autolink", level: int = logging.INFO) -> logging.Logger:
    """
    Configure structured logging with timestamp and level.
    
    Args:
        name: Logger name
        level: Logging level (default: INFO)
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    
    # Format: [2025-12-27 16:15:30] INFO: Message
    formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(formatter)
    
    logger.addHandler(console_handler)
    return logger


class HistoryManager:
    """
    Manages interaction history to prevent duplicate actions.
    Tracks posts published, comments made, and likes given.
    """
    
    def __init__(self, history_file: Path = config.HISTORY_FILE):
        """
        Initialize history manager.
        
        Args:
            history_file: Path to history JSON file
        """
        self.history_file = history_file
        self.history = self._load_history()
        self.logger = setup_logger("history")
    
    def _load_history(self) -> Dict:
        """Load history from JSON file or create empty structure."""
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                self.logger.warning(f"Corrupted history file, creating new one")
                return self._empty_history()
        return self._empty_history()
    
    def _empty_history(self) -> Dict:
        """Create empty history structure."""
        return {
            "posts": [],
            "comments": [],
            "likes": [],
            "daily_stats": {}
        }
    
    def _save_history(self):
        """Save history to JSON file."""
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(self.history, f, indent=2, ensure_ascii=False)
    
    def _get_today_key(self) -> str:
        """Get today's date as string key (YYYY-MM-DD)."""
        return datetime.now().strftime("%Y-%m-%d")
    
    def add_post(self, content: str, url: Optional[str] = None):
        """Record a published post."""
        self.history["posts"].append({
            "content": content[:100],  # Store first 100 chars
            "url": url,
            "timestamp": datetime.now().isoformat()
        })
        self._increment_daily_stat("posts")
        self._save_history()
    
    def add_comment(self, post_url: str, comment_text: str):
        """Record a comment made."""
        self.history["comments"].append({
            "post_url": post_url,
            "comment": comment_text[:100],
            "timestamp": datetime.now().isoformat()
        })
        self._increment_daily_stat("comments")
        self._save_history()
    
    def add_like(self, post_url: str):
        """Record a like given."""
        self.history["likes"].append({
            "post_url": post_url,
            "timestamp": datetime.now().isoformat()
        })
        self._increment_daily_stat("likes")
        self._save_history()
    
    def _increment_daily_stat(self, action_type: str):
        """Increment daily counter for action type."""
        today = self._get_today_key()
        if today not in self.history["daily_stats"]:
            self.history["daily_stats"][today] = {"posts": 0, "comments": 0, "likes": 0}
        self.history["daily_stats"][today][action_type] += 1
    
    def get_daily_stats(self) -> Dict[str, int]:
        """Get today's action counts."""
        today = self._get_today_key()
        return self.history["daily_stats"].get(today, {"posts": 0, "comments": 0, "likes": 0})
    
    def has_interacted_with(self, post_url: str) -> bool:
        """Check if already commented or liked this post."""
        for comment in self.history["comments"]:
            if comment["post_url"] == post_url:
                return True
        for like in self.history["likes"]:
            if like["post_url"] == post_url:
                return True
        return False
    
    def can_post_today(self) -> bool:
        """Check if daily post limit not exceeded."""
        stats = self.get_daily_stats()
        return stats["posts"] < config.MAX_POSTS_PER_DAY
    
    def can_comment_today(self) -> bool:
        """Check if daily comment limit not exceeded."""
        stats = self.get_daily_stats()
        return stats["comments"] < config.MAX_COMMENTS_PER_DAY
    
    def can_like_today(self) -> bool:
        """Check if daily like limit not exceeded."""
        stats = self.get_daily_stats()
        return stats["likes"] < config.MAX_LIKES_PER_DAY
