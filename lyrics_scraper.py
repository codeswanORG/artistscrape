"""
Lyrics Scraper Module
Handles fetching lyrics from various sources while respecting robots.txt and rate limits.
"""

import requests
import time
import re
from urllib.parse import quote, urljoin, urlparse
from bs4 import BeautifulSoup
import urllib.robotparser


class LyricsScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (compatible; LyricsScraper/1.0; Educational/Research)'
        })
        
        # Rate limiting
        self.request_delay = 2.0  # seconds between requests
        self.last_request_time = {}  # per domain
        
        # Robots.txt cache
        self.robots_cache = {}
        
        # Known lyrics sources (add more as needed)
        self.lyrics_sources = [
            {
                'name': 'AZLyrics',
                'base_url': 'https://www.azlyrics.com',
                'search_pattern': 'https://search.azlyrics.com/search.php?q={query}',
                'parser': self.parse_azlyrics
            },
            {
                'name': 'Lyrics.com',
                'base_url': 'https://www.lyrics.com',
                'search_pattern': 'https://www.lyrics.com/serp.php?st={query}',
                'parser': self.parse_lyrics_com
            }
        ]
    
    def check_robots_txt(self, url):
        """Check if we're allowed to access this URL according to robots.txt"""
        try:
            parsed_url = urlparse(url)
            domain = f"{parsed_url.scheme}://{parsed_url.netloc}"
            
            if domain not in self.robots_cache:
                robots_url = urljoin(domain, '/robots.txt')
                rp = urllib.robotparser.RobotFileParser()
                rp.set_url(robots_url)
                rp.read()
                self.robots_cache[domain] = rp
            
            return self.robots_cache[domain].can_fetch(self.session.headers['User-Agent'], url)
            
        except Exception:
            # If we can't check robots.txt, err on the side of caution
            return False
    
    def rate_limit_domain(self, url):
        """Enforce rate limiting per domain"""
        domain = urlparse(url).netloc
        current_time = time.time()
        
        if domain in self.last_request_time:
            time_since_last = current_time - self.last_request_time[domain]
            if time_since_last < self.request_delay:
                time.sleep(self.request_delay - time_since_last)
        
        self.last_request_time[domain] = time.time()
    
    def safe_request(self, url, timeout=10):
        """Make a safe HTTP request with robots.txt check and rate limiting"""
        try:
            # Check robots.txt
            if not self.check_robots_txt(url):
                return None
            
            # Rate limit
            self.rate_limit_domain(url)
            
            response = self.session.get(url, timeout=timeout)
            response.raise_for_status()
            return response
            
        except requests.exceptions.RequestException:
            return None
    
    def search_lyrics(self, artist_name, song_title):
        """Search for lyrics across multiple sources"""
        
        # Try multiple approaches in order of preference
        approaches = [
            self.search_lyrics_ovh,
            self.search_azlyrics,
            self.search_musixmatch_style,
            self.search_generic_sites
        ]
        
        for approach in approaches:
            try:
                result = approach(artist_name, song_title)
                if result and result.get('lyrics'):
                    return result
            except Exception:
                continue
        
        return None
    
    def search_lyrics_ovh(self, artist_name, song_title):
        """Search using lyrics.ovh API (free, no key required)"""
        try:
            # Clean artist and song names
            clean_artist = re.sub(r'[^\w\s-]', '', artist_name).strip()
            clean_title = re.sub(r'[^\w\s-]', '', song_title).strip()
            
            # Remove common track suffixes
            clean_title = re.sub(r'\s*\(.*?\)\s*$', '', clean_title)
            clean_title = re.sub(r'\s*\[.*?\]\s*$', '', clean_title)
            clean_title = re.sub(r'\s*(skit|interlude|intro|outro)\s*$', '', clean_title, flags=re.IGNORECASE)
            
            url = f"https://api.lyrics.ovh/v1/{quote(clean_artist)}/{quote(clean_title)}"
            
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if 'lyrics' in data and data['lyrics']:
                    lyrics_text = data['lyrics'].strip()
                    if len(lyrics_text) > 20:  # Basic validation
                        return {
                            'lyrics': lyrics_text,
                            'source': 'lyrics.ovh',
                            'artist': clean_artist,
                            'title': clean_title
                        }
            
            return None
            
        except Exception:
            return None
    
    def search_azlyrics(self, artist_name, song_title):
        """Search AZLyrics with proper URL construction"""
        try:
            # Clean names for AZLyrics URL format
            clean_artist = re.sub(r'[^\w]', '', artist_name.lower())
            clean_title = re.sub(r'[^\w]', '', song_title.lower())
            
            # Remove common prefixes/suffixes
            clean_title = re.sub(r'(skit|interlude|intro|outro)$', '', clean_title)
            
            if len(clean_artist) < 2 or len(clean_title) < 2:
                return None
            
            # AZLyrics URL pattern
            url = f"https://www.azlyrics.com/lyrics/{clean_artist}/{clean_title}.html"
            
            # Check robots.txt first
            if not self.check_robots_txt(url):
                return None
            
            self.rate_limit_domain(url)
            
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # AZLyrics puts lyrics in a div with no class, usually after "Sorry about that"
                lyrics_div = None
                divs = soup.find_all('div')
                
                for i, div in enumerate(divs):
                    if div.get('class') is None and 'Sorry about that' in div.get_text():
                        # Lyrics are usually in the next div without class
                        for j in range(i+1, min(i+5, len(divs))):
                            next_div = divs[j]
                            if (next_div.get('class') is None and 
                                len(next_div.get_text().strip()) > 100):
                                lyrics_div = next_div
                                break
                        break
                
                if lyrics_div:
                    lyrics_text = lyrics_div.get_text().strip()
                    lyrics_text = self.clean_lyrics_text(lyrics_text)
                    
                    if lyrics_text and len(lyrics_text) > 50:
                        return {
                            'lyrics': lyrics_text,
                            'source': 'azlyrics.com',
                            'artist': artist_name,
                            'title': song_title
                        }
            
            return None
            
        except Exception:
            return None
    
    def search_musixmatch_style(self, artist_name, song_title):
        """Search using MusixMatch-style approach"""
        try:
            # Clean the search terms
            clean_artist = re.sub(r'[^\w\s]', ' ', artist_name).strip()
            clean_title = re.sub(r'[^\w\s]', ' ', song_title).strip()
            
            # Remove track indicators
            clean_title = re.sub(r'\s*\(.*?(skit|interlude|intro|outro).*?\)\s*', '', clean_title, flags=re.IGNORECASE)
            
            # Try a generic lyrics search API or site
            search_query = f"{clean_artist} {clean_title} lyrics"
            
            # For educational purposes, we'll implement a simple search
            # This would normally hit MusixMatch API or similar service
            return self.search_generic_lyrics_api(clean_artist, clean_title)
            
        except Exception:
            return None
    
    def search_generic_lyrics_api(self, artist_name, song_title):
        """Generic lyrics API search (placeholder for various APIs)"""
        try:
            # This could be expanded to use other free lyrics APIs
            # like lyrics-api.org, lyricsgenius (with API key), etc.
            
            # For now, try a simple approach
            return None
            
        except Exception:
            return None
    
    def search_generic_sites(self, artist_name, song_title):
        """Search generic lyrics sites as fallback"""
        try:
            # Clean search terms
            clean_artist = artist_name.strip()
            clean_title = song_title.strip()
            
            # Remove common artifacts that prevent finding lyrics
            clean_title = re.sub(r'\s*\(.*?(skit|interlude|intro|outro).*?\)\s*', '', clean_title, flags=re.IGNORECASE)
            clean_title = re.sub(r'\s*(skit|interlude|intro|outro)\s*$', '', clean_title, flags=re.IGNORECASE)
            
            if len(clean_title.strip()) < 3:
                return None
            
            # Try Genius-style scraping
            return self.search_genius_scrape(clean_artist, clean_title)
            
        except Exception:
            return None
    
    def search_genius_scrape(self, artist_name, song_title):
        """Scrape Genius for lyrics"""
        try:
            # Create Genius-style URL
            clean_artist = re.sub(r'[^\w\s]', '', artist_name)
            clean_title = re.sub(r'[^\w\s]', '', song_title)
            
            # Genius URL format
            url_parts = f"{clean_artist}-{clean_title}".lower().replace(' ', '-')
            url_parts = re.sub(r'-+', '-', url_parts)  # Remove multiple dashes
            
            url = f"https://genius.com/{url_parts}-lyrics"
            
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Look for lyrics containers - Genius uses specific data attributes
                lyrics_containers = soup.find_all('div', {'data-lyrics-container': 'true'})
                
                if not lyrics_containers:
                    # Try alternative selectors for different Genius layouts
                    potential_containers = [
                        soup.find('div', class_=re.compile(r'lyrics|Lyrics')),
                        soup.find('div', {'id': 'lyrics-root'}),
                        soup.find('div', {'class': 'SongPageGrid-sc-1sx8lzq-0'})
                    ]
                    lyrics_containers = [c for c in potential_containers if c]
                
                lyrics_text = ''
                for container in lyrics_containers:
                    # Remove script, style, and navigation elements
                    for unwanted in container.find_all(['script', 'style', 'nav', 'header', 'footer']):
                        unwanted.decompose()
                    
                    # Remove contributor info and other metadata
                    for unwanted in container.find_all(['div'], class_=re.compile(r'contributor|metadata|header')):
                        unwanted.decompose()
                    
                    text = container.get_text()
                    lyrics_text += text + '\n'
                
                if lyrics_text:
                    lyrics_text = self.clean_genius_lyrics(lyrics_text)
                    if lyrics_text and len(lyrics_text) > 50:
                        return {
                            'lyrics': lyrics_text,
                            'source': 'genius.com',
                            'artist': artist_name,
                            'title': song_title
                        }
            
            return None
            
        except Exception:
            return None
    
    def clean_genius_lyrics(self, lyrics_text):
        """Clean Genius-specific artifacts from lyrics"""
        if not lyrics_text:
            return None
        
        # Remove Genius-specific artifacts
        lyrics_text = re.sub(r'\d+\s*Contributors?.*?Lyrics', '', lyrics_text, flags=re.IGNORECASE)
        lyrics_text = re.sub(r'Translations.*?Lyrics', '', lyrics_text, flags=re.IGNORECASE)
        lyrics_text = re.sub(r'See.*?Live', '', lyrics_text, flags=re.IGNORECASE)
        lyrics_text = re.sub(r'Get tickets.*', '', lyrics_text, flags=re.IGNORECASE)
        lyrics_text = re.sub(r'You might also like.*', '', lyrics_text, flags=re.IGNORECASE)
        lyrics_text = re.sub(r'Embed.*', '', lyrics_text, flags=re.IGNORECASE)
        
        # Remove language list artifacts
        lyrics_text = re.sub(r'(Português|Svenska|Polski|Русский|Dansk|Español|فارسی|Italiano|Türkçe|Deutsch|Français|Ελληνικά)\s*', '', lyrics_text, flags=re.IGNORECASE)
        
        # Remove song description text
        lyrics_text = re.sub(r'.*?examines.*?phenomenon.*?\.', '', lyrics_text, flags=re.DOTALL)
        lyrics_text = re.sub(r'.*?biggest hit.*?album.*?\.', '', lyrics_text, flags=re.DOTALL)
        lyrics_text = re.sub(r'.*?single off.*?album.*?\.', '', lyrics_text, flags=re.DOTALL)
        
        # Clean up the remaining text
        lyrics_text = self.clean_lyrics_text(lyrics_text)
        
        return lyrics_text
    
    def clean_lyrics_text(self, lyrics_text):
        """Clean and format lyrics text"""
        if not lyrics_text:
            return None
        
        # Remove extra whitespace
        lyrics_text = re.sub(r'\n\n+', '\n\n', lyrics_text)
        lyrics_text = re.sub(r' +', ' ', lyrics_text)
        
        # Remove common artifacts but keep structure
        lyrics_text = re.sub(r'Advertisement\s*', '', lyrics_text, flags=re.IGNORECASE)
        lyrics_text = re.sub(r'Submit\s*Corrections\s*', '', lyrics_text, flags=re.IGNORECASE)
        
        # Clean up but preserve verse/chorus markers that might be useful
        lyrics_text = lyrics_text.strip()
        
        # Basic validation
        lines = lyrics_text.split('\n')
        if len(lines) < 3:  # Too short to be real lyrics
            return None
        
        return lyrics_text
    
    def search_source(self, query, artist_name, song_title, source):
        """Search a specific source for lyrics"""
        try:
            search_url = source['search_pattern'].format(query=quote(query))
            response = self.safe_request(search_url)
            
            if not response:
                return None
            
            # Parse the search results to find the song page
            soup = BeautifulSoup(response.text, 'html.parser')
            song_url = self.find_song_url(soup, artist_name, song_title, source)
            
            if not song_url:
                return None
            
            # Fetch the lyrics page
            lyrics_response = self.safe_request(song_url)
            if not lyrics_response:
                return None
            
            # Parse lyrics from the page
            return source['parser'](lyrics_response.text)
            
        except Exception:
            return None
    
    def find_song_url(self, soup, artist_name, song_title, source):
        """Find the URL for the specific song from search results"""
        # This would need to be implemented for each specific source
        # For now, return None as placeholder
        return None
    
    def parse_azlyrics(self, html_content):
        """Parse lyrics from AZLyrics page"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # AZLyrics typically puts lyrics in a div without a class
            # This is a simplified approach
            lyrics_divs = soup.find_all('div')
            for div in lyrics_divs:
                if div.get('class') is None and len(div.get_text()) > 100:
                    # Clean up the lyrics
                    lyrics_text = div.get_text()
                    lyrics_text = re.sub(r'\n\n+', '\n\n', lyrics_text)
                    lyrics_text = lyrics_text.strip()
                    
                    if self.is_likely_lyrics(lyrics_text):
                        return lyrics_text
            
            return None
            
        except Exception:
            return None
    
    def parse_lyrics_com(self, html_content):
        """Parse lyrics from Lyrics.com page"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Look for lyrics container
            lyrics_container = soup.find('pre', {'id': 'lyric-body-text'})
            if lyrics_container:
                lyrics_text = lyrics_container.get_text()
                lyrics_text = re.sub(r'\n\n+', '\n\n', lyrics_text)
                lyrics_text = lyrics_text.strip()
                
                if self.is_likely_lyrics(lyrics_text):
                    return lyrics_text
            
            return None
            
        except Exception:
            return None
    
    def is_likely_lyrics(self, text):
        """Heuristic to determine if text looks like song lyrics"""
        if not text or len(text) < 50:
            return False
        
        # Check for common lyrics patterns
        lines = text.split('\n')
        if len(lines) < 5:
            return False
        
        # Look for verse/chorus patterns, repetition, etc.
        # This is a simplified check
        return True
    
    def clean_lyrics(self, lyrics_text):
        """Clean and format lyrics text"""
        if not lyrics_text:
            return None
        
        # Remove extra whitespace
        lyrics_text = re.sub(r'\n\n+', '\n\n', lyrics_text)
        lyrics_text = re.sub(r' +', ' ', lyrics_text)
        
        # Remove common artifacts
        lyrics_text = re.sub(r'\[.*?\]', '', lyrics_text)  # Remove [Verse], [Chorus] tags
        lyrics_text = re.sub(r'\(.*?\)', '', lyrics_text)  # Remove (repeat) type annotations
        
        return lyrics_text.strip()


class GeniusLyricsAPI:
    """
    Wrapper for Genius API (requires API key)
    This is a more reliable source for lyrics but requires registration
    """
    
    def __init__(self, access_token=None):
        self.access_token = access_token
        self.base_url = "https://api.genius.com"
        self.session = requests.Session()
        
        if access_token:
            self.session.headers.update({
                'Authorization': f'Bearer {access_token}',
                'User-Agent': 'LyricsScraper/1.0'
            })
    
    def search_song(self, query):
        """Search for a song on Genius"""
        if not self.access_token:
            return None
        
        try:
            url = f"{self.base_url}/search"
            params = {'q': query}
            
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            if data['response']['hits']:
                return data['response']['hits'][0]['result']
            
            return None
            
        except Exception:
            return None
    
    def get_song_lyrics(self, song_url):
        """Get lyrics from a Genius song URL"""
        try:
            # Note: Genius API doesn't provide lyrics directly
            # You need to scrape the song page
            response = requests.get(song_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Genius uses various div classes for lyrics
            lyrics_containers = soup.find_all('div', {'data-lyrics-container': 'true'})
            
            if not lyrics_containers:
                # Fallback to other possible containers
                lyrics_containers = soup.find_all('div', class_=re.compile('lyrics'))
            
            lyrics_text = ''
            for container in lyrics_containers:
                lyrics_text += container.get_text() + '\n'
            
            return lyrics_text.strip() if lyrics_text else None
            
        except Exception:
            return None
