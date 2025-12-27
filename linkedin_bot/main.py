"""
AutoLink Agent - LinkedIn Automation Main Entry Point
CLI for content curation, post generation, publishing, and engagement.
"""
import argparse
import sys
from modules.logger import setup_logger, HistoryManager
from modules.browser import LinkedInDriver
import config


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="AutoLink Agent - LinkedIn Automation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --curate                    # Curate news only
  python main.py --generate                  # Generate post from curated news
  python main.py --publish --approve         # Publish with human approval
  python main.py --engage                    # Community engagement (likes + comments)
  python main.py --full                      # Run complete workflow
        """
    )
    
    # Action flags
    parser.add_argument("--curate", action="store_true", 
                       help="Curate news articles")
    parser.add_argument("--generate", action="store_true",
                       help="Generate LinkedIn post from curated news")
    parser.add_argument("--publish", action="store_true",
                       help="Publish generated post to LinkedIn")
    parser.add_argument("--engage", action="store_true",
                       help="Engage with community (likes + comments)")
    parser.add_argument("--full", action="store_true",
                       help="Run full workflow (curate → generate → publish → engage)")
    parser.add_argument("--approve", action="store_true",
                       help="Require human approval before posting")
    
    # Parse arguments
    args = parser.parse_args()
    
    # Setup logger
    logger = setup_logger()
    
    # Check if at least one action is specified
    if not any([args.curate, args.generate, args.publish, args.engage, args.full]):
        parser.print_help()
        sys.exit(1)
    
    logger.info("=== AutoLink Agent Started ===")
    logger.info(f"Keywords: {', '.join(config.KEYWORDS)}")
    logger.info(f"Daily Limits: {config.MAX_POSTS_PER_DAY} posts, {config.MAX_COMMENTS_PER_DAY} comments, {config.MAX_LIKES_PER_DAY} likes")
    
    # Initialize history manager
    history = HistoryManager()
    stats = history.get_daily_stats()
    logger.info(f"Today's stats: {stats['posts']} posts, {stats['comments']} comments, {stats['likes']} likes")
    
    try:
        if args.full:
            logger.info("Running FULL workflow...")
            news_list = run_curate(logger)
            if news_list:
                post = run_generate(logger, args.approve, news_list)
                if post:
                    run_publish(logger, history, post)
            run_engage(logger, history)
        else:
            news_list = None
            post = None
            
            if args.curate:
                news_list = run_curate(logger)
            if args.generate:
                if not news_list:
                    logger.warning("[GENERATE] No curated news available. Run --curate first.")
                else:
                    post = run_generate(logger, args.approve, news_list)
            if args.publish:
                if not post:
                    logger.warning("[PUBLISH] No generated post available. Run --generate first.")
                else:
                    run_publish(logger, history, post)
            if args.engage:
                run_engage(logger, history)
        
        logger.info("=== AutoLink Agent Finished Successfully ===")
        
    except KeyboardInterrupt:
        logger.warning("Interrupted by user")
        sys.exit(130)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


def run_curate(logger):
    """Run content curation workflow."""
    from modules.content import ContentScouter
    
    logger.info("[CURATE] Starting news curation...")
    
    try:
        scouter = ContentScouter()
        news_list = scouter.search(max_results=3)
        
        if not news_list:
            logger.warning("[CURATE] No news found for configured keywords")
            return None
        
        logger.info(f"[CURATE] Found {len(news_list)} articles:")
        for i, news in enumerate(news_list, 1):
            logger.info(f"  {i}. [{news.theme}] {news.title}")
            logger.info(f"     URL: {news.url}")
        
        return news_list
        
    except Exception as e:
        logger.error(f"[CURATE] Failed: {e}", exc_info=True)
        return None


def run_generate(logger, require_approval: bool = False, news_list=None):
    """Run post generation workflow."""
    from modules.ai_writer import AIWriter
    
    logger.info("[GENERATE] Starting post generation...")
    if require_approval:
        logger.info("[GENERATE] Human approval mode enabled")
    
    if not news_list:
        logger.error("[GENERATE] No news provided")
        return None
    
    try:
        writer = AIWriter()
        
        # Use first news article
        news = news_list[0]
        logger.info(f"[GENERATE] Using news: {news.title}")
        
        post = writer.generate_post(news.summary, news.theme)
        
        if not post:
            logger.error("[GENERATE] Failed to generate post")
            return None
        
        logger.info(f"[GENERATE] Post generated successfully ({len(post.content)} chars)")
        logger.info(f"[GENERATE] Provider: {post.provider}")
        logger.info(f"[GENERATE] Hashtags: {', '.join(post.hashtags)}")
        
        # FR-006: Human approval
        if require_approval:
            print("\n" + "="*60)
            print("GENERATED POST:")
            print("="*60)
            print(post.content)
            print("="*60)
            approval = input("\nApprove this post? (yes/no): ").strip().lower()
            
            if approval in ['yes', 'y']:
                post.status = 'approved'
                logger.info("[GENERATE] Post approved by user")
            else:
                logger.info("[GENERATE] Post rejected by user")
                return None
        
        return post
        
    except Exception as e:
        logger.error(f"[GENERATE] Failed: {e}", exc_info=True)
        return None


def run_publish(logger, history: HistoryManager, post=None):
    """Run post publishing workflow."""
    from modules.browser import LinkedInDriver
    
    logger.info("[PUBLISH] Starting post publishing...")
    
    if not post:
        logger.error("[PUBLISH] No post provided")
        return
    
    # Check daily limit (NFR-006)
    if not history.can_post_today():
        logger.warning(f"[PUBLISH] Daily post limit reached ({config.MAX_POSTS_PER_DAY}). Skipping.")
        return
    
    # Check session duration before starting
    driver = None
    
    try:
        # Initialize driver
        driver = LinkedInDriver()
        driver.init_driver()
        
        # Navigate to LinkedIn
        if not driver.navigate_to_post_page():
            logger.error("[PUBLISH] Failed to navigate to LinkedIn")
            return
        
        # Publish post
        if driver.publish_post(post.content):
            logger.info("[PUBLISH] Post published successfully!")
            
            # Record in history
            history.add_post(post.content)
            post.status = 'published'
            
            logger.info(f"[PUBLISH] Daily stats: {history.get_daily_stats()['posts']}/{config.MAX_POSTS_PER_DAY} posts")
        else:
            logger.error("[PUBLISH] Failed to publish post")
        
    except Exception as e:
        logger.error(f"[PUBLISH] Failed: {e}", exc_info=True)
    
    finally:
        if driver:
            driver.close()


def run_engage(logger, history: HistoryManager):
    """Run community engagement workflow."""
    from modules.browser import LinkedInDriver
    from modules.ai_writer import AIWriter
    import random
    
    logger.info("[ENGAGE] Starting community engagement...")
    
    # Check daily limits (NFR-006)
    stats = history.get_daily_stats()
    logger.info(f"[ENGAGE] Today: {stats['comments']}/{config.MAX_COMMENTS_PER_DAY} comments, {stats['likes']}/{config.MAX_LIKES_PER_DAY} likes")
    
    if not history.can_comment_today() and not history.can_like_today():
        logger.warning("[ENGAGE] Daily limits reached for both comments and likes. Skipping.")
        return
    
    driver = None
    
    try:
        # Initialize driver and AI writer
        driver = LinkedInDriver()
        driver.init_driver()
        writer = AIWriter()
        
        # Search for posts with each keyword (NFR-003: randomize)
        keywords = random.sample(config.KEYWORDS, len(config.KEYWORDS))
        
        engaged_count = 0
        target_engagements = 3  # FR-010: interact with 3 posts
        
        for keyword in keywords:
            if engaged_count >= target_engagements:
                break
            
            # Search posts
            post_urls = driver.search_posts(keyword, max_results=5)
            
            for post_url in post_urls:
                if engaged_count >= target_engagements:
                    break
                
                # Skip if already interacted (FR-010: avoid duplicates)
                if history.has_interacted_with(post_url):
                    logger.info(f"[ENGAGE] Already interacted with {post_url}, skipping")
                    continue
                
                # Check session duration (NFR-005)
                if not driver.check_session_duration():
                    logger.warning("[ENGAGE] Session duration exceeded, stopping")
                    return
                
                # Like post (if limit not reached)
                if history.can_like_today():
                    if driver.like_post(post_url):
                        history.add_like(post_url)
                        logger.info(f"[ENGAGE] Liked post ({stats['likes'] + 1}/{config.MAX_LIKES_PER_DAY})")
                
                # Comment on post (if limit not reached)
                if history.can_comment_today():
                    # Generate contextual comment with AI
                    comment_prompt = f"Escreva um comentário profissional e engajador sobre {keyword} para LinkedIn. Máximo 2 linhas."
                    
                    try:
                        # Use AI to generate comment
                        if writer.provider == "openai":
                            comment_text, _ = writer._generate_with_openai(comment_prompt)
                        else:
                            comment_text = writer._generate_with_ollama(comment_prompt)
                        
                        comment_text = comment_text.strip()[:200]  # Limit length
                        
                        if driver.comment_on_post(post_url, comment_text):
                            history.add_comment(post_url, comment_text)
                            logger.info(f"[ENGAGE] Commented on post ({stats['comments'] + 1}/{config.MAX_COMMENTS_PER_DAY})")
                            engaged_count += 1
                    
                    except Exception as e:
                        logger.warning(f"[ENGAGE] Failed to generate/post comment: {e}")
                
                # Update stats
                stats = history.get_daily_stats()
        
        logger.info(f"[ENGAGE] Engaged with {engaged_count} posts")
        
    except Exception as e:
        logger.error(f"[ENGAGE] Failed: {e}", exc_info=True)
    
    finally:
        if driver:
            driver.close()


if __name__ == "__main__":
    main()
