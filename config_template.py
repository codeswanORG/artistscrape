"""
Configuration file for Artist Data Collector
Copy this file to config.py and add your API keys
"""

# API Configuration
API_KEYS = {
    # Spotify API (optional - for additional metadata)
    'SPOTIFY_CLIENT_ID': '',
    'SPOTIFY_CLIENT_SECRET': '',
    
    # Genius API (optional - for better lyrics access)
    'GENIUS_ACCESS_TOKEN': '',
    
    # Last.fm API (optional - for additional metadata)
    'LASTFM_API_KEY': '',
    'LASTFM_SECRET': '',
}

# Scraping Configuration
SCRAPING_CONFIG = {
    # Delay between requests (seconds)
    'REQUEST_DELAY': 2.0,
    
    # Request timeout (seconds)
    'REQUEST_TIMEOUT': 10,
    
    # Maximum retries for failed requests
    'MAX_RETRIES': 3,
    
    # User agent for web requests
    'USER_AGENT': 'ArtistDataCollector/1.0 (Educational/Research Purpose)',
    
    # Respect robots.txt
    'RESPECT_ROBOTS_TXT': True,
}

# Output Configuration
OUTPUT_CONFIG = {
    # Default output directory
    'DEFAULT_OUTPUT_DIR': './output',
    
    # File naming convention
    'FILENAME_TEMPLATE': '{artist}_{type}_training.json',
    
    # Include metadata in output files
    'INCLUDE_METADATA': True,
    
    # Pretty print JSON output
    'PRETTY_PRINT_JSON': True,
}

# Data Collection Configuration
COLLECTION_CONFIG = {
    # Maximum number of albums to process
    'MAX_ALBUMS': 50,
    
    # Maximum number of tracks per album
    'MAX_TRACKS_PER_ALBUM': 30,
    
    # Include album artwork URLs
    'INCLUDE_ARTWORK_URLS': True,
    
    # Include track durations
    'INCLUDE_TRACK_DURATIONS': True,
    
    # Include release countries/regions
    'INCLUDE_RELEASE_REGIONS': True,
}
