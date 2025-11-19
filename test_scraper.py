#!/usr/bin/env python3
"""
Simple test script for the Pinterest scraper
"""
from pinterest_scraper import PinterestScraper

def test_scraper():
    print("Testing Pinterest Scraper...")
    print("-" * 50)
    
    try:
        scraper = PinterestScraper()
        print("✓ Scraper initialized successfully")
        
        # Test driver setup
        print("\nTesting Chrome driver setup...")
        scraper.setup_driver()
        print("✓ Chrome driver initialized successfully")
        
        # Test navigation
        print("\nTesting navigation to Pinterest...")
        scraper.driver.get("https://www.pinterest.com")
        print(f"✓ Successfully navigated to Pinterest")
        print(f"  Page title: {scraper.driver.title}")
        
        scraper.close_driver()
        print("\n✓ All tests passed!")
        
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_scraper()
