import streamlit as st
import os
from pathlib import Path
from pinterest_scraper import PinterestScraper, get_trending_posts
import json
from PIL import Image

# Page configuration
st.set_page_config(
    page_title="Pinterest Post Downloader",
    page_icon="📌",
    layout="wide"
)

# Title and description
st.title("📌 Pinterest Post Downloader")
st.write(
    "Download the most liked/saved posts from Pinterest along with their top comments. "
    "Search for specific topics or get trending posts."
)

# Sidebar for configuration
st.sidebar.header("⚙️ Configuration")

# Search mode selection
search_mode = st.sidebar.radio(
    "Search Mode",
    ["Search by Keyword", "Get Trending Posts"]
)

# Number of posts to download
max_posts = st.sidebar.slider(
    "Number of Posts",
    min_value=1,
    max_value=20,
    value=5,
    help="Maximum number of posts to download"
)

# Search query input (only for keyword search)
search_query = ""
if search_mode == "Search by Keyword":
    search_query = st.sidebar.text_input(
        "Search Query",
        placeholder="e.g., home decor, recipes, fashion",
        help="Enter keywords to search for on Pinterest"
    )

# Download button
download_button = st.sidebar.button(
    "🚀 Start Download",
    type="primary",
    use_container_width=True
)

# Initialize session state
if 'results' not in st.session_state:
    st.session_state.results = []
if 'download_complete' not in st.session_state:
    st.session_state.download_complete = False

# Progress container
progress_container = st.container()

# Main content area
if download_button:
    # Validate input
    if search_mode == "Search by Keyword" and not search_query:
        st.error("⚠️ Please enter a search query!")
    else:
        st.session_state.download_complete = False
        st.session_state.results = []
        
        # Progress indicators
        with progress_container:
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            def update_progress(message):
                status_text.info(f"📥 {message}")
            
            try:
                # Create scraper instance
                scraper = PinterestScraper()
                
                # Start scraping
                if search_mode == "Search by Keyword":
                    update_progress(f"Searching for '{search_query}'...")
                    results = scraper.scrape_and_download(
                        search_query,
                        max_posts,
                        progress_callback=update_progress
                    )
                else:
                    update_progress("Fetching trending posts...")
                    results = get_trending_posts(
                        max_posts,
                        progress_callback=update_progress
                    )
                
                st.session_state.results = results
                st.session_state.download_complete = True
                
                progress_bar.progress(100)
                status_text.success(f"✅ Download complete! Successfully downloaded {sum(1 for r in results if r['success'])}/{len(results)} posts.")
                
            except Exception as e:
                status_text.error(f"❌ Error: {str(e)}")
                st.error(f"An error occurred: {str(e)}")

# Display results
if st.session_state.download_complete and st.session_state.results:
    st.divider()
    st.header("📊 Downloaded Posts")
    
    # Summary statistics
    total_posts = len(st.session_state.results)
    successful_downloads = sum(1 for r in st.session_state.results if r['success'])
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Posts", total_posts)
    with col2:
        st.metric("Successful Downloads", successful_downloads)
    with col3:
        st.metric("Success Rate", f"{(successful_downloads/total_posts*100):.1f}%")
    
    st.divider()
    
    # Display each post
    for idx, result in enumerate(st.session_state.results):
        if result['success']:
            post_data = result['post_data']
            image_path = result['image_path']
            
            with st.expander(f"📌 Post #{post_data.get('pin_number', idx+1)} - {post_data.get('saves_count', 'N/A')} saves", expanded=True):
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    # Display image
                    if image_path and os.path.exists(image_path):
                        try:
                            img = Image.open(image_path)
                            st.image(img, use_container_width=True)
                        except Exception as e:
                            st.error(f"Error loading image: {str(e)}")
                    else:
                        st.warning("Image not available")
                
                with col2:
                    # Display post information
                    st.subheader("Post Details")
                    
                    if post_data.get('description'):
                        st.write("**Description:**")
                        st.write(post_data['description'][:300] + "..." if len(post_data.get('description', '')) > 300 else post_data.get('description', ''))
                    
                    st.write(f"**Saves:** {post_data.get('saves_count', 'N/A')}")
                    st.write(f"**URL:** [{post_data.get('url', 'N/A')}]({post_data.get('url', '#')})")
                    
                    # Display top comment
                    if post_data.get('top_comment'):
                        st.write("**🔥 Top Comment:**")
                        top_comment = post_data['top_comment']
                        st.info(f"💬 {top_comment.get('text', 'N/A')}\n\n👍 {top_comment.get('likes', 0)} likes")
                    
                    # Display all comments
                    if post_data.get('comments') and len(post_data['comments']) > 1:
                        with st.expander(f"View all {len(post_data['comments'])} comments"):
                            for comment in post_data['comments']:
                                st.write(f"💬 {comment.get('text', '')}")
                                st.caption(f"👍 {comment.get('likes', 0)} likes")
                                st.divider()
                    
                    # Download paths
                    st.write("**Downloaded Files:**")
                    st.code(f"Image: {image_path}")
                    if result.get('metadata_path'):
                        st.code(f"Metadata: {result['metadata_path']}")
        else:
            # Show failed downloads
            st.error(f"❌ Post #{idx+1} failed to download: {result.get('error', 'Unknown error')}")

# Information section
with st.sidebar:
    st.divider()
    st.subheader("ℹ️ Information")
    st.write(
        "This tool scrapes Pinterest posts and downloads them with their metadata. "
        "Downloaded files are saved in the `downloads/pinterest_posts/` directory."
    )
    
    st.write("**Features:**")
    st.write("- 🔍 Search by keyword")
    st.write("- 📈 Get trending posts")
    st.write("- 💬 Extract top comments")
    st.write("- 📥 Download high-quality images")
    st.write("- 📊 Save metadata as JSON")
    
    st.divider()
    st.caption("⚠️ Note: Please respect Pinterest's Terms of Service and rate limits.")

# Footer
st.divider()
st.caption("Made with ❤️ using Streamlit | Pinterest Post Downloader v1.0")
