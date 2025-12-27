"""
Browser automation module using Selenium WebDriver.
Provides LinkedInDriver class for stealth automation with human-like behavior.
"""
import time
import random
from pathlib import Path
from typing import Optional
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import config
from .logger import setup_logger


class LinkedInDriver:
    """
    Selenium WebDriver wrapper for LinkedIn automation with stealth features.
    Implements random delays, persistent Chrome profile, and graceful error handling.
    """
    
    def __init__(self, chrome_profile_path: Optional[str] = None):
        """
        Initialize LinkedIn driver with Chrome profile.
        
        Args:
            chrome_profile_path: Path to Chrome user data directory
        """
        self.logger = setup_logger("browser")
        self.driver = None
        self.chrome_profile_path = chrome_profile_path or config.CHROME_PROFILE_PATH
        self.session_start_time = None
        
    def init_driver(self):
        """Initialize Chrome WebDriver with stealth options."""
        try:
            chrome_options = Options()
            
            # Use persistent Chrome profile (NFR-010)
            if self.chrome_profile_path:
                chrome_options.add_argument(f"user-data-dir={self.chrome_profile_path}")
                self.logger.info(f"Using Chrome profile: {self.chrome_profile_path}")
            
            # Stealth options
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            # Initialize driver
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Track session start time (NFR-005: max 30min)
            self.session_start_time = time.time()
            
            self.logger.info("Chrome WebDriver initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize Chrome WebDriver: {e}")
            raise
    
    def random_delay(self, min_delay: Optional[float] = None, max_delay: Optional[float] = None):
        """
        Insert random delay to simulate human behavior (NFR-002).
        
        Args:
            min_delay: Minimum delay in seconds (default: config.MIN_DELAY)
            max_delay: Maximum delay in seconds (default: config.MAX_DELAY)
        """
        min_d = min_delay if min_delay is not None else config.MIN_DELAY
        max_d = max_delay if max_delay is not None else config.MAX_DELAY
        
        delay = random.uniform(min_d, max_d)
        self.logger.debug(f"Waiting {delay:.2f}s (human simulation)")
        time.sleep(delay)
    
    def check_session_duration(self) -> bool:
        """
        Check if session duration exceeds limit (NFR-005: 30min max).
        
        Returns:
            True if session is still valid, False if exceeded
        """
        if not self.session_start_time:
            return True
        
        elapsed_minutes = (time.time() - self.session_start_time) / 60
        max_minutes = config.MAX_SESSION_DURATION_MINUTES
        
        if elapsed_minutes >= max_minutes:
            self.logger.warning(f"Session duration exceeded {max_minutes} minutes. Stopping for stealth.")
            return False
        
        return True
    
    def navigate_to_post_page(self) -> bool:
        """
        Navigate to LinkedIn post creation page (FR-008).
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.logger.info("Navigating to LinkedIn home...")
            self.driver.get("https://www.linkedin.com/feed/")
            
            # Random delay (NFR-002)
            self.random_delay()
            
            # Check if authenticated (edge case)
            if "login" in self.driver.current_url.lower():
                self.logger.error("Not authenticated! Chrome profile may be invalid.")
                return False
            
            self.logger.info("Successfully navigated to LinkedIn feed")
            return True
            
        except Exception as e:
            self.logger.error(f"Navigation failed: {e}")
            return False
    
    def publish_post(self, content: str) -> bool:
        """
        Publish post to LinkedIn (FR-008).
        Uses XPath selectors with fallback hierarchy (NFR-001).
        
        Args:
            content: Post content to publish
            
        Returns:
            True if published successfully, False otherwise
        """
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.common.exceptions import TimeoutException, NoSuchElementException
        
        try:
            # Find "Start a post" button with XPath (NFR-001)
            self.logger.info("Looking for post creation button...")
            
            # Fallback hierarchy: text search -> aria-label -> class
            start_post_selectors = [
                "//button[contains(text(), 'Start a post')]",
                "//button[contains(text(), 'Começar um post')]",  # Portuguese
                "//button[@aria-label='Start a post']",
                "//button[contains(@class, 'share-box')]"
            ]
            
            start_button = None
            for selector in start_post_selectors:
                try:
                    start_button = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    break
                except TimeoutException:
                    continue
            
            if not start_button:
                self.logger.error("Could not find 'Start a post' button (NFR-008: graceful degradation)")
                return False
            
            # Click to open post editor
            self.random_delay()
            start_button.click()
            self.logger.info("Clicked 'Start a post' button")
            
            # Wait for editor to appear
            self.random_delay()
            
            # Find text editor with XPath
            editor_selectors = [
                "//div[@role='textbox'][@aria-label]",
                "//div[@contenteditable='true']",
                "//div[contains(@class, 'ql-editor')]"
            ]
            
            editor = None
            for selector in editor_selectors:
                try:
                    editor = WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.XPATH, selector))
                    )
                    break
                except TimeoutException:
                    continue
            
            if not editor:
                self.logger.error("Could not find post editor")
                return False
            
            # Type content with delay (simulate human typing)
            self.logger.info("Typing post content...")
            editor.click()
            self.random_delay(min_delay=1, max_delay=3)
            editor.send_keys(content)
            
            # Wait before publishing
            self.random_delay()
            
            # Find and click "Post" button
            post_button_selectors = [
                "//button[contains(text(), 'Post')]",
                "//button[contains(text(), 'Publicar')]",  # Portuguese
                "//button[@aria-label='Post']",
                "//button[contains(@class, 'share-actions__primary-action')]"
            ]
            
            post_button = None
            for selector in post_button_selectors:
                try:
                    post_button = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    break
                except TimeoutException:
                    continue
            
            if not post_button:
                self.logger.error("Could not find 'Post' button")
                return False
            
            # Final delay before publishing
            self.random_delay()
            post_button.click()
            
            self.logger.info("Post published successfully!")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to publish post: {e}")
            return False
    
    def close(self):
        """Close WebDriver and cleanup."""
        if self.driver:
            self.driver.quit()
            self.logger.info("Chrome WebDriver closed")
    
    def search_posts(self, keyword: str, max_results: int = 3) -> list:
        """
        Search for posts by keyword on LinkedIn (FR-009).
        
        Args:
            keyword: Search keyword
            max_results: Maximum posts to return (default: 3)
            
        Returns:
            List of post URLs
        """
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.common.exceptions import TimeoutException
        
        try:
            # Navigate to search
            search_url = f"https://www.linkedin.com/search/results/content/?keywords={keyword}"
            self.logger.info(f"Searching for posts: {keyword}")
            self.driver.get(search_url)
            
            self.random_delay()
            
            # Find post elements (NFR-001: XPath with fallback)
            post_selectors = [
                "//div[@data-id]//a[contains(@href, '/posts/')]",
                "//div[contains(@class, 'feed-shared-update')]//a[contains(@href, '/posts/')]"
            ]
            
            post_links = []
            for selector in post_selectors:
                try:
                    elements = self.driver.find_elements(By.XPATH, selector)
                    if elements:
                        # Extract unique URLs
                        urls = list(set([elem.get_attribute('href') for elem in elements if elem.get_attribute('href')]))
                        post_links.extend(urls[:max_results])
                        break
                except Exception:
                    continue
            
            # Filter out sponsored posts
            filtered_posts = [url for url in post_links if '/ads/' not in url][:max_results]
            
            self.logger.info(f"Found {len(filtered_posts)} posts for '{keyword}'")
            return filtered_posts
            
        except Exception as e:
            self.logger.error(f"Search failed: {e}")
            return []
    
    def like_post(self, post_url: str) -> bool:
        """
        Like a LinkedIn post (FR-010).
        
        Args:
            post_url: URL of the post to like
            
        Returns:
            True if liked successfully
        """
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.common.exceptions import TimeoutException
        
        try:
            self.logger.info(f"Navigating to post: {post_url}")
            self.driver.get(post_url)
            self.random_delay()
            
            # Find like button with XPath fallback
            like_selectors = [
                "//button[@aria-label='Like']//span[contains(@class, 'reaction-button')]",
                "//button[contains(@aria-label, 'React')]",
                "//button[contains(@class, 'reactions-react-button')]"
            ]
            
            like_button = None
            for selector in like_selectors:
                try:
                    like_button = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    break
                except TimeoutException:
                    continue
            
            if not like_button:
                self.logger.warning("Could not find like button")
                return False
            
            self.random_delay()
            like_button.click()
            self.logger.info("Post liked successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to like post: {e}")
            return False
    
    def comment_on_post(self, post_url: str, comment_text: str) -> bool:
        """
        Comment on a LinkedIn post (FR-010).
        
        Args:
            post_url: URL of the post
            comment_text: Comment text to post
            
        Returns:
            True if commented successfully
        """
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.common.exceptions import TimeoutException
        
        try:
            self.logger.info(f"Commenting on post: {post_url}")
            self.driver.get(post_url)
            self.random_delay()
            
            # Find comment box
            comment_selectors = [
                "//div[@role='textbox'][@aria-label]",
                "//div[contains(@class, 'ql-editor')]",
                "//div[@contenteditable='true']"
            ]
            
            comment_box = None
            for selector in comment_selectors:
                try:
                    comment_box = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    break
                except TimeoutException:
                    continue
            
            if not comment_box:
                self.logger.warning("Could not find comment box")
                return False
            
            # Type comment
            self.random_delay()
            comment_box.click()
            self.random_delay(min_delay=1, max_delay=3)
            comment_box.send_keys(comment_text)
            
            # Find and click post comment button
            self.random_delay()
            
            post_comment_selectors = [
                "//button[contains(text(), 'Post')]",
                "//button[contains(text(), 'Comentar')]",
                "//button[@type='submit']"
            ]
            
            post_button = None
            for selector in post_comment_selectors:
                try:
                    post_button = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    break
                except TimeoutException:
                    continue
            
            if not post_button:
                self.logger.warning("Could not find post comment button")
                return False
            
            self.random_delay()
            post_button.click()
            self.logger.info("Comment posted successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to comment: {e}")
            return False
