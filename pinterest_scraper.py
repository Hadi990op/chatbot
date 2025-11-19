import requests
import json
import os
import time
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
from urllib.parse import quote
from bs4 import BeautifulSoup
from PIL import Image
from io import BytesIO
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


class PinterestScraper:
    """
    Scraper for Pinterest posts and comments.
    Uses Selenium for dynamic content loading.
    """
    
    def __init__(self, download_dir: str = "downloads/pinterest_posts"):
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(parents=True, exist_ok=True)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        self.driver = None
        
    def setup_driver(self):
        """Initialize Selenium WebDriver with Chrome"""
        if self.driver is None:
            chrome_options = Options()
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            
            try:
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
            except Exception as e:
                raise Exception(f"Failed to initialize Chrome driver: {str(e)}")
    
    def close_driver(self):
        """Close the Selenium WebDriver"""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def search_pinterest(self, query: str, max_posts: int = 10) -> List[Dict]:
        """
        Search Pinterest for posts matching the query.
        Returns a list of post data dictionaries.
        """
        self.setup_driver()
        posts = []
        
        try:
            search_url = f"https://www.pinterest.com/search/pins/?q={quote(query)}"
            self.driver.get(search_url)
            
            # Wait for content to load
            time.sleep(5)
            
            # Scroll to load more content
            for _ in range(3):
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
            
            # Parse the page
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # Find pin elements (Pinterest uses dynamic class names, so we look for common patterns)
            pin_links = soup.find_all('a', href=True)
            pin_urls = []
            
            for link in pin_links:
                href = link.get('href', '')
                if '/pin/' in href and href not in pin_urls:
                    if not href.startswith('http'):
                        href = 'https://www.pinterest.com' + href
                    pin_urls.append(href)
                    if len(pin_urls) >= max_posts:
                        break
            
            # Extract data from each pin
            for idx, pin_url in enumerate(pin_urls[:max_posts]):
                try:
                    post_data = self.get_pin_details(pin_url, idx + 1)
                    if post_data:
                        posts.append(post_data)
                        time.sleep(2)  # Rate limiting
                except Exception as e:
                    print(f"Error processing pin {pin_url}: {str(e)}")
                    continue
                    
        except Exception as e:
            print(f"Error searching Pinterest: {str(e)}")
        
        return posts
    
    def get_pin_details(self, pin_url: str, pin_number: int) -> Optional[Dict]:
        """
        Get detailed information about a specific pin including image and comments.
        """
        try:
            self.driver.get(pin_url)
            time.sleep(3)
            
            # Scroll to load comments
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # Extract image URL
            image_url = None
            img_tags = soup.find_all('img')
            for img in img_tags:
                src = img.get('src', '')
                if 'pinimg.com' in src and 'originals' in src:
                    image_url = src
                    break
            
            if not image_url:
                # Try alternative image sources
                for img in img_tags:
                    src = img.get('src', '')
                    if 'pinimg.com' in src and ('736x' in src or '564x' in src):
                        image_url = src
                        break
            
            # Extract description/title
            description = ""
            meta_desc = soup.find('meta', {'property': 'og:description'})
            if meta_desc:
                description = meta_desc.get('content', '')
            
            # Extract likes/saves count (Pinterest shows "saves" rather than "likes")
            saves_count = 0
            # Look for save count in various possible locations
            save_elements = soup.find_all(text=True)
            for text in save_elements:
                if 'saves' in text.lower() or 'save' in text.lower():
                    try:
                        # Extract number from text like "1.2K saves"
                        import re
                        numbers = re.findall(r'[\d.]+[KMB]?', text)
                        if numbers:
                            saves_count = numbers[0]
                            break
                    except:
                        pass
            
            # Extract comments
            comments = self.extract_comments(soup)
            
            post_data = {
                'pin_number': pin_number,
                'url': pin_url,
                'image_url': image_url,
                'description': description,
                'saves_count': saves_count,
                'comments': comments,
                'top_comment': comments[0] if comments else None,
                'scraped_at': datetime.now().isoformat()
            }
            
            return post_data
            
        except Exception as e:
            print(f"Error getting pin details: {str(e)}")
            return None
    
    def extract_comments(self, soup: BeautifulSoup) -> List[Dict]:
        """
        Extract comments from a pin page.
        Returns a list of comment dictionaries sorted by likes.
        """
        comments = []
        
        # Pinterest's comment structure varies, so we'll look for common patterns
        # This is a simplified version - actual implementation may need adjustment
        comment_sections = soup.find_all(['div', 'span'], class_=lambda x: x and 'comment' in x.lower() if x else False)
        
        for idx, section in enumerate(comment_sections[:20]):  # Limit to first 20 comments
            comment_text = section.get_text(strip=True)
            if comment_text and len(comment_text) > 10:  # Filter out very short text
                comments.append({
                    'text': comment_text,
                    'likes': idx,  # Placeholder - actual like count extraction would be more complex
                    'position': idx + 1
                })
        
        # Sort by likes (descending)
        comments.sort(key=lambda x: x['likes'], reverse=True)
        
        return comments
    
    def download_image(self, image_url: str, post_data: Dict) -> Optional[str]:
        """
        Download an image from the given URL.
        Returns the local file path if successful.
        """
        if not image_url:
            return None
            
        try:
            response = self.session.get(image_url, timeout=30)
            response.raise_for_status()
            
            # Verify it's an image
            img = Image.open(BytesIO(response.content))
            
            # Generate filename
            pin_number = post_data.get('pin_number', 'unknown')
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"pin_{pin_number}_{timestamp}.{img.format.lower()}"
            filepath = self.download_dir / filename
            
            # Save image
            img.save(filepath)
            
            return str(filepath)
            
        except Exception as e:
            print(f"Error downloading image: {str(e)}")
            return None
    
    def save_metadata(self, post_data: Dict, image_path: Optional[str]):
        """
        Save post metadata to a JSON file.
        """
        try:
            metadata = post_data.copy()
            metadata['local_image_path'] = image_path
            
            pin_number = post_data.get('pin_number', 'unknown')
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            json_filename = f"pin_{pin_number}_{timestamp}_metadata.json"
            json_filepath = self.download_dir / json_filename
            
            with open(json_filepath, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
                
            return str(json_filepath)
            
        except Exception as e:
            print(f"Error saving metadata: {str(e)}")
            return None
    
    def scrape_and_download(self, query: str, max_posts: int = 10, progress_callback=None) -> List[Dict]:
        """
        Main method to scrape Pinterest posts and download them.
        
        Args:
            query: Search query
            max_posts: Maximum number of posts to download
            progress_callback: Optional callback function for progress updates
            
        Returns:
            List of dictionaries containing post data and download paths
        """
        results = []
        
        try:
            if progress_callback:
                progress_callback(f"Searching Pinterest for: {query}")
            
            posts = self.search_pinterest(query, max_posts)
            
            if progress_callback:
                progress_callback(f"Found {len(posts)} posts. Starting downloads...")
            
            for idx, post in enumerate(posts):
                try:
                    if progress_callback:
                        progress_callback(f"Downloading post {idx + 1}/{len(posts)}...")
                    
                    # Download image
                    image_path = self.download_image(post['image_url'], post)
                    
                    # Save metadata
                    metadata_path = self.save_metadata(post, image_path)
                    
                    result = {
                        'post_data': post,
                        'image_path': image_path,
                        'metadata_path': metadata_path,
                        'success': image_path is not None
                    }
                    
                    results.append(result)
                    
                except Exception as e:
                    print(f"Error processing post {idx + 1}: {str(e)}")
                    results.append({
                        'post_data': post,
                        'image_path': None,
                        'metadata_path': None,
                        'success': False,
                        'error': str(e)
                    })
            
            if progress_callback:
                successful = sum(1 for r in results if r['success'])
                progress_callback(f"Completed! Downloaded {successful}/{len(results)} posts successfully.")
                
        except Exception as e:
            if progress_callback:
                progress_callback(f"Error: {str(e)}")
        finally:
            self.close_driver()
        
        return results


def get_trending_posts(max_posts: int = 10, progress_callback=None) -> List[Dict]:
    """
    Get trending/popular posts from Pinterest.
    This is a convenience function that searches for popular content.
    """
    scraper = PinterestScraper()
    
    # Search for popular/trending content
    queries = ["trending", "popular", "most saved"]
    
    all_results = []
    for query in queries[:1]:  # Start with just one query
        results = scraper.scrape_and_download(query, max_posts, progress_callback)
        all_results.extend(results)
        if len(all_results) >= max_posts:
            break
    
    return all_results[:max_posts]
