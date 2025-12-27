"""
Content curation module using DuckDuckGo search.
Provides ContentScouter class for finding relevant news articles.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Optional
from duckduckgo_search import DDGS
import config
from .logger import setup_logger


@dataclass
class CuratedNews:
    """Represents a curated news article."""
    title: str
    url: str
    summary: str
    theme: str
    scraped_at: str
    
    def __post_init__(self):
        """Validate URL format (FR-003a)."""
        if not self.url.startswith(('http://', 'https://')):
            raise ValueError(f"Invalid URL format: {self.url}")


class ContentScouter:
    """
    Searches and curates relevant news articles using DuckDuckGo.
    Implements ranking criteria: keyword match, recency, trusted domains (FR-002).
    """
    
    def __init__(self, keywords: Optional[List[str]] = None):
        """
        Initialize content scouter.
        
        Args:
            keywords: List of keywords for search (default: config.KEYWORDS)
        """
        self.keywords = keywords or config.KEYWORDS
        self.logger = setup_logger("content")
        self.trusted_domains = ['.gov', '.edu', 'bbc.com', 'reuters.com', 'nature.com']
    
    def search(self, max_results: int = 3) -> List[CuratedNews]:
        """
        Search for relevant news articles (FR-002).
        
        Ranking criteria:
        1. Exact keyword match in title
        2. Most recent date
        3. Trusted domains (.gov, .edu, news portals)
        
        Args:
            max_results: Maximum number of articles to return (default: 3)
            
        Returns:
            List of CuratedNews objects (empty list if no results - FR-003b)
        """
        all_results = []
        
        for keyword in self.keywords:
            self.logger.info(f"Searching for: {keyword}")
            
            try:
                # Search with DuckDuckGo (NFR-013: 30s timeout)
                with DDGS(timeout=config.DUCKDUCKGO_TIMEOUT) as ddgs:
                    # Search news from last 24 hours
                    results = ddgs.text(
                        keyword,
                        region='wt-wt',
                        safesearch='moderate',
                        timelimit='d',  # Last day
                        max_results=10
                    )
                    
                    for result in results:
                        try:
                            news = self._parse_result(result, keyword)
                            if news:
                                all_results.append(news)
                        except ValueError as e:
                            self.logger.warning(f"Invalid result: {e}")
                            continue
                
            except Exception as e:
                self.logger.error(f"DuckDuckGo search failed for '{keyword}': {e}")
                # NFR-019: Continue in degraded mode
                continue
        
        # Rank and filter results
        ranked_results = self._rank_results(all_results)
        
        # Return top N results (FR-002: 3 notícias)
        top_results = ranked_results[:max_results]
        
        if not top_results:
            self.logger.warning("No news found (FR-003b: return empty list)")
            return []
        
        self.logger.info(f"Found {len(top_results)} relevant articles")
        return top_results
    
    def _parse_result(self, result: dict, keyword: str) -> Optional[CuratedNews]:
        """
        Parse DuckDuckGo result into CuratedNews.
        
        Args:
            result: DuckDuckGo search result dict
            keyword: Search keyword used
            
        Returns:
            CuratedNews object or None if invalid
        """
        title = result.get('title', '')
        url = result.get('href', '')
        body = result.get('body', '')
        
        if not title or not url:
            return None
        
        # Extract summary (max 500 chars - FR-003)
        summary = body[:500] if body else title
        
        # Create CuratedNews (validates URL format)
        return CuratedNews(
            title=title,
            url=url,
            summary=summary,
            theme=keyword,
            scraped_at=datetime.now().isoformat()
        )
    
    def _rank_results(self, results: List[CuratedNews]) -> List[CuratedNews]:
        """
        Rank results by relevance criteria (FR-002).
        
        Criteria:
        1. Exact keyword match in title (higher score)
        2. Trusted domain (bonus points)
        3. Most recent (implicit via timelimit='d')
        
        Args:
            results: List of CuratedNews
            
        Returns:
            Sorted list by relevance score
        """
        def score_result(news: CuratedNews) -> int:
            score = 0
            
            # Exact keyword match in title
            if any(kw.lower() in news.title.lower() for kw in self.keywords):
                score += 10
            
            # Trusted domain bonus
            if any(domain in news.url.lower() for domain in self.trusted_domains):
                score += 5
            
            return score
        
        # Sort by score (descending)
        return sorted(results, key=score_result, reverse=True)
