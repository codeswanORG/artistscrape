# ArtistScrape v0.1.0

A comprehensive Python GUI application for collecting artist data including discography, lyrics, and biographical information for LLM training purposes.

## Features

### Lyrics Collection
- Fetches artist discography from MusicBrainz
- Retrieves tracklists from official studio albums
- Scrapes lyrics from multiple sources (respecting robots.txt)
- Includes album titles, release dates, and timestamps
- Formats data specifically for LLM training

### Biographical Data
- Fetches Wikipedia articles about the artist
- Includes multiple biographical sources
- Preserves timestamps and metadata
- Formats content for training purposes

### Key Features
- **Ethical Scraping**: Respects robots.txt and implements rate limiting
- **Comprehensive Timestamps**: Includes release dates and collection timestamps
- **Album Reference**: Full album titles and metadata included
- **Error Handling**: Robust error handling for network requests
- **Training Format**: Output specifically formatted for LLM training
- **GUI Interface**: Easy-to-use tkinter interface

## Installation

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure API Keys** (Optional)
   - Copy `config_template.py` to `config.py`
   - Add your API keys for better data access:
     - Spotify API (optional)
     - Genius API (optional)
     - Last.fm API (optional)

## Usage

### GUI Application
```bash
python main.py
```

1. Enter the artist name
2. Select collection options:
   - ✅ Collect Lyrics & Discography
   - ✅ Collect Biography Data
   - ✅ Include Release Timestamps
   - ✅ Include Album Titles
3. Choose output directory
4. Click "Start Collection"

### Output Files

The tool generates several files:

1. **`{artist}_lyrics_training.json`** - Discography and lyrics data
2. **`{artist}_bio_training.json`** - Biographical data
3. **`{artist}_complete_training.json`** - Combined training dataset

### Data Structure

#### Lyrics Training Data
```json
{
  "type": "music_training_data",
  "artist": "Artist Name",
  "collection_timestamp": "2025-08-06T...",
  "training_examples": [
    {
      "context": {
        "artist": "Artist Name",
        "album": "Album Title",
        "track": "Song Title",
        "track_number": 1,
        "release_date": "1980-12-08",
        "duration": 240000
      },
      "content": {
        "type": "song_lyrics",
        "lyrics": "Song lyrics content...",
        "source": "lyrics_website"
      },
      "metadata": {
        "collection_timestamp": "2025-08-06T...",
        "data_quality": "high"
      }
    }
  ]
}
```

#### Biography Training Data
```json
{
  "type": "biography_training_data",
  "artist": "Artist Name",
  "collection_timestamp": "2025-08-06T...",
  "training_examples": [
    {
      "context": {
        "artist": "Artist Name",
        "source": "wikipedia",
        "article_title": "Artist Name",
        "content_type": "summary"
      },
      "content": {
        "type": "biographical_summary",
        "text": "Artist biographical information..."
      },
      "metadata": {
        "collection_timestamp": "2025-08-06T...",
        "word_count": 150
      }
    }
  ]
}
```

## Data Sources

### Primary Sources
- **MusicBrainz**: Discography and album metadata
- **Wikipedia**: Biographical information
- **Multiple Lyrics Sites**: Lyrics content (with respect to robots.txt)

### API Support
- **Spotify API**: Enhanced metadata (optional)
- **Genius API**: High-quality lyrics (optional)
- **Last.fm API**: Additional metadata (optional)

## Ethical Considerations

### Web Scraping Ethics
- ✅ Respects robots.txt files
- ✅ Implements rate limiting (configurable delays)
- ✅ Uses appropriate User-Agent headers
- ✅ Handles errors gracefully
- ✅ Educational/research purpose only

### Data Usage
- For educational and research purposes
- Respects copyright and fair use
- Encourages use of official APIs when available
- Includes source attribution in all collected data

## Configuration

### Scraping Settings
```python
SCRAPING_CONFIG = {
    'REQUEST_DELAY': 2.0,  # Seconds between requests
    'REQUEST_TIMEOUT': 10,
    'MAX_RETRIES': 3,
    'RESPECT_ROBOTS_TXT': True,
}
```

### Collection Limits
```python
COLLECTION_CONFIG = {
    'MAX_ALBUMS': 50,
    'MAX_TRACKS_PER_ALBUM': 30,
    'INCLUDE_ARTWORK_URLS': True,
    'INCLUDE_TRACK_DURATIONS': True,
}
```

## Technical Details

### Dependencies
- `tkinter` - GUI interface
- `requests` - HTTP requests
- `beautifulsoup4` - HTML parsing
- `wikipedia-api` - Wikipedia access
- `musicbrainzngs` - MusicBrainz API
- `spotipy` - Spotify API (optional)
- `python-dateutil` - Date parsing
- `ttkthemes` - Modern GUI themes

### Architecture
- **main.py**: GUI application
- **data_collector.py**: Core collection logic
- **lyrics_scraper.py**: Lyrics scraping functionality
- **utils.py**: Data formatting and utilities
- **config.py**: Configuration settings

## Troubleshooting

### Common Issues

1. **No lyrics found**
   - Try alternative artist name spellings
   - Check if artist exists in MusicBrainz
   - Verify internet connection

2. **Wikipedia access issues**
   - Some articles may have disambiguation
   - Network timeouts can occur
   - Try again later if rate limited

3. **API rate limiting**
   - Increase delay in configuration
   - Check API quotas if using official APIs
   - Wait before retrying

### Performance Tips
- Use official APIs when possible (faster, more reliable)
- Adjust rate limiting based on source requirements
- Process smaller artists first to test configuration

## Legal Notice

This tool is designed for educational and research purposes. Users are responsible for:
- Respecting website terms of service
- Following copyright and fair use guidelines
- Using collected data ethically
- Obtaining proper permissions for commercial use

Always check the robots.txt and terms of service of websites before scraping.
