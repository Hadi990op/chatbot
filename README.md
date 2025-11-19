# 📌 Pinterest Post Downloader

A powerful Streamlit application that downloads the most liked/saved posts from Pinterest along with their top comments.

## Features

- 🔍 **Search by Keyword**: Find posts based on specific topics or keywords
- 📈 **Trending Posts**: Get the most popular and trending content
- 💬 **Comment Extraction**: Automatically extracts and ranks comments by likes
- 📥 **High-Quality Downloads**: Downloads original quality images
- 📊 **Metadata Storage**: Saves post information in JSON format
- 🎨 **Beautiful UI**: Clean and intuitive Streamlit interface

## How it Works

The application uses Selenium with Chrome to scrape Pinterest posts dynamically:

1. Searches Pinterest for posts matching your query
2. Extracts post details (images, descriptions, save counts)
3. Retrieves and sorts comments by popularity
4. Downloads images and saves metadata locally

## Installation

### Prerequisites

- Python 3.9+
- Google Chrome browser
- pip package manager

### Setup

1. Install the required dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Ensure Google Chrome is installed on your system

## Usage

1. Run the Streamlit app:

   ```bash
   streamlit run streamlit_app.py
   ```

2. Open your browser and navigate to the provided URL (usually `http://localhost:8501`)

3. Configure your search:
   - Choose between "Search by Keyword" or "Get Trending Posts"
   - Set the number of posts to download (1-20)
   - Enter your search query (if using keyword search)

4. Click "Start Download" and wait for the process to complete

5. View the downloaded posts with their images, descriptions, and top comments

## Downloaded Files

All downloaded content is saved in the `downloads/pinterest_posts/` directory:

- **Images**: High-quality images from Pinterest posts
- **Metadata**: JSON files containing post details, comments, and statistics

## File Structure

```
.
├── streamlit_app.py          # Main Streamlit application
├── pinterest_scraper.py      # Pinterest scraping logic
├── requirements.txt          # Python dependencies
├── test_scraper.py          # Test script for the scraper
└── downloads/
    └── pinterest_posts/     # Downloaded images and metadata
```

## Dependencies

- **streamlit**: Web application framework
- **selenium**: Browser automation
- **webdriver-manager**: Automatic ChromeDriver management
- **beautifulsoup4**: HTML parsing
- **requests**: HTTP requests
- **Pillow**: Image processing
- **lxml**: XML/HTML parser

## Important Notes

⚠️ **Terms of Service**: Please respect Pinterest's Terms of Service and rate limits when using this tool.

⚠️ **Rate Limiting**: The scraper includes built-in delays to avoid overwhelming Pinterest's servers.

⚠️ **Authentication**: Some content may require Pinterest authentication. The current version works with publicly available content.

## Troubleshooting

### Chrome Driver Issues

If you encounter Chrome driver errors:

1. Ensure Google Chrome is installed
2. The webdriver-manager package should automatically download the correct ChromeDriver
3. Check that Chrome is accessible from the command line: `google-chrome --version`

### Scraping Issues

If posts aren't being scraped correctly:

1. Pinterest's HTML structure may have changed
2. Try reducing the number of posts to download
3. Check your internet connection
4. Ensure you're not being rate-limited by Pinterest

## Development

To test the scraper independently:

```bash
python3 test_scraper.py
```

This will verify that Chrome driver is working correctly.

## License

See LICENSE file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

Made with ❤️ using Streamlit | Pinterest Post Downloader v1.0
