# API Contracts: AutoLink Agent

**Feature**: 001-linkedin-automation  
**Date**: 2025-12-27

## Internal Module Interfaces

### ContentScouter (modules/content.py)

```python
class ContentScouter:
    def search(self, keywords: list[str], max_results: int = 3) -> list[CuratedNews]:
        """
        Search for news articles matching keywords.
        
        Args:
            keywords: List of search terms
            max_results: Maximum articles to return (default 3)
            
        Returns:
            List of CuratedNews objects with title, url, summary
            
        Raises:
            SearchError: If search service unavailable
        """
        pass
```

### AIWriter (modules/ai_writer.py)

```python
class AIWriter:
    def generate_post(self, news: CuratedNews) -> GeneratedPost:
        """
        Generate LinkedIn post from curated news.
        
        Args:
            news: CuratedNews object with title and summary
            
        Returns:
            GeneratedPost with content, hashtags, status=draft
            
        Raises:
            LLMError: If API unavailable or quota exceeded
        """
        pass
    
    def generate_comment(self, post_context: str) -> str:
        """
        Generate contextual comment for a LinkedIn post.
        
        Args:
            post_context: Text content of the post to comment on
            
        Returns:
            Comment string (max 2 sentences)
            
        Raises:
            LLMError: If API unavailable
        """
        pass
```

### LinkedInDriver (modules/browser.py)

```python
class LinkedInDriver:
    def __init__(self, chrome_profile_path: str):
        """Initialize with Chrome profile for persistent session."""
        pass
    
    def publish_post(self, content: str) -> bool:
        """
        Publish post to LinkedIn.
        
        Args:
            content: Full post text including hashtags
            
        Returns:
            True if published successfully
            
        Raises:
            ElementNotFoundError: If UI elements changed
            DailyLimitError: If post limit reached
        """
        pass
    
    def search_posts(self, keyword: str) -> list[str]:
        """
        Search LinkedIn for posts matching keyword.
        
        Args:
            keyword: Search term
            
        Returns:
            List of post URLs (max 3, excluding ads)
        """
        pass
    
    def engage(self, post_url: str, action: str) -> bool:
        """
        Engage with a post (like or comment).
        
        Args:
            post_url: URL of the post
            action: "like" or "comment"
            
        Returns:
            True if action successful
        """
        pass
```

### HistoryManager (modules/logger.py)

```python
class HistoryManager:
    def is_already_engaged(self, post_url: str) -> bool:
        """Check if post was already engaged with."""
        pass
    
    def log_interaction(self, interaction: Interaction) -> None:
        """Log interaction to history."""
        pass
    
    def get_daily_stats(self, date: date) -> DailyStats:
        """Get stats for a specific date."""
        pass
    
    def can_post_today(self) -> bool:
        """Check if post limit allows posting."""
        pass
    
    def can_comment_today(self) -> bool:
        """Check if comment limit allows commenting."""
        pass
```
