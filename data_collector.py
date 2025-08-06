"""
Artist Data Collector Module
Handles the collection of artist discography, lyrics, and biographical data
with proper timestamps and metadata for LLM training.
"""

import requests
import time
import json
import os
import re
from datetime import datetime, date
from urllib.parse import quote
from bs4 import BeautifulSoup
import wikipediaapi as wikipedia
import musicbrainzngs
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
from dateutil.parser import parse as parse_date
from lyrics_scraper import LyricsScraper, GeniusLyricsAPI


class ArtistDataCollector:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'ArtistDataCollector/1.0 (Educational/Research Purpose)'
        })
        
        # Rate limiting
        self.request_delay = 1.0  # seconds between requests
        self.last_request_time = 0
        
        # Progress callback
        self.progress_callback = None
        self.stop_requested = False
        
        # Initialize APIs
        self.setup_apis()
        
        # Initialize lyrics scraper
        self.lyrics_scraper = LyricsScraper()
    
    def setup_apis(self):
        """Setup various music APIs"""
        try:
            # MusicBrainz setup
            musicbrainzngs.set_useragent("ArtistDataCollector", "1.0")
            
            # Spotify setup (you'll need to add your credentials)
            # For now, we'll use public endpoints and other sources
            self.spotify = None
            
        except Exception as e:
            if self.progress_callback:
                self.progress_callback(f"⚠️ API setup warning: {str(e)}")
    
    def set_progress_callback(self, callback):
        """Set callback function for progress updates"""
        self.progress_callback = callback
    
    def stop(self):
        """Request to stop the collection process"""
        self.stop_requested = True
    
    def log(self, message):
        """Log a message via callback if available"""
        if self.progress_callback:
            self.progress_callback(message)
        else:
            print(message)
    
    def rate_limit(self):
        """Enforce rate limiting between requests"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.request_delay:
            time.sleep(self.request_delay - time_since_last)
        self.last_request_time = time.time()
    
    def safe_request(self, url, timeout=10):
        """Make a safe HTTP request with error handling"""
        if self.stop_requested:
            return None
            
        try:
            self.rate_limit()
            response = self.session.get(url, timeout=timeout)
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as e:
            self.log(f"⚠️ Request failed for {url}: {str(e)}")
            return None
    
    def collect_artist_data(self, artist_name, options):
        """Main method to collect all artist data"""
        result = {
            'success': False,
            'files_created': [],
            'data': {}
        }
        
        try:
            self.log(f"🎵 Starting data collection for: {artist_name}")
            
            # Collect discography and lyrics
            if options.get('collect_lyrics', True):
                self.log("📀 Collecting discography and lyrics...")
                lyrics_data = self.collect_lyrics_data(artist_name, options)
                result['data']['lyrics'] = lyrics_data
                
                if lyrics_data:
                    lyrics_file = self.save_lyrics_data(artist_name, lyrics_data, options)
                    if lyrics_file:
                        result['files_created'].append(lyrics_file)
            
            # Collect biographical data
            if options.get('collect_bio', True):
                self.log("📚 Collecting biographical data...")
                bio_data = self.collect_bio_data(artist_name, options)
                result['data']['bio'] = bio_data
                
                if bio_data:
                    bio_file = self.save_bio_data(artist_name, bio_data, options)
                    if bio_file:
                        result['files_created'].append(bio_file)
            
            # Create combined training file
            if result['data']:
                combined_file = self.create_combined_training_file(artist_name, result['data'], options)
                if combined_file:
                    result['files_created'].append(combined_file)
            
            result['success'] = True
            return result
            
        except Exception as e:
            result['error'] = str(e)
            self.log(f"❌ Collection failed: {str(e)}")
            return result
    
    def collect_lyrics_data(self, artist_name, options):
        """Collect discography and lyrics data"""
        lyrics_data = {
            'artist': artist_name,
            'collection_timestamp': datetime.now().isoformat(),
            'albums': []
        }
        
        try:
            # Get discography from MusicBrainz
            self.log("🔍 Searching for artist in MusicBrainz...")
            artist_info = self.get_musicbrainz_artist(artist_name)
            
            if not artist_info:
                self.log("⚠️ Artist not found in MusicBrainz, trying alternative methods...")
                return self.collect_lyrics_alternative(artist_name, options)
            
            # Get albums
            albums = self.get_artist_albums(artist_info['id'])
            self.log(f"📀 Found {len(albums)} albums")
            
            for i, album in enumerate(albums):
                if self.stop_requested:
                    break
                    
                self.log(f"🎵 Processing album {i+1}/{len(albums)}: {album['title']}")
                
                album_data = {
                    'title': album['title'],
                    'release_date': album.get('release_date'),
                    'release_timestamp': self.format_timestamp(album.get('release_date')),
                    'mbid': album.get('id'),
                    'tracks': []
                }
                
                # Get track list
                tracks = self.get_album_tracks(album['id'])
                
                for track in tracks:
                    if self.stop_requested:
                        break
                        
                    track_data = {
                        'title': track['title'],
                        'track_number': track.get('number'),
                        'duration': track.get('duration'),
                        'lyrics': None
                    }
                    
                    # Try to get lyrics
                    self.log(f"   🎤 Fetching lyrics for: {track['title']}")
                    lyrics = self.get_track_lyrics(artist_name, track['title'])
                    if lyrics:
                        track_data['lyrics'] = lyrics
                        self.log(f"   ✅ Lyrics found for: {track['title']}")
                    else:
                        self.log(f"   ❌ No lyrics found for: {track['title']}")
                    
                    album_data['tracks'].append(track_data)
                
                lyrics_data['albums'].append(album_data)
            
            return lyrics_data
            
        except Exception as e:
            self.log(f"❌ Error collecting lyrics data: {str(e)}")
            return None
    
    def collect_lyrics_alternative(self, artist_name, options):
        """Alternative method to collect lyrics using web scraping"""
        self.log("🔍 Using alternative method for discography...")
        
        # This would implement web scraping from sites like Discogs, AllMusic, etc.
        # For now, return a basic structure
        return {
            'artist': artist_name,
            'collection_timestamp': datetime.now().isoformat(),
            'albums': [],
            'note': 'Alternative collection method used - limited data available'
        }
    
    def get_musicbrainz_artist(self, artist_name):
        """Search for artist in MusicBrainz with improved matching"""
        try:
            # Try exact search first
            result = musicbrainzngs.search_artists(artist=artist_name, limit=20)
            exact_match = None
            
            if result['artist-list']:
                # Find exact matches, filtering out tribute bands
                for artist in result['artist-list']:
                    if (artist['name'].lower() == artist_name.lower() and 
                        not self.is_tribute_or_cover_band(artist)):
                        exact_match = artist
                        break
            
            # If no exact match, try alias search
            if not exact_match:
                try:
                    alias_result = musicbrainzngs.search_artists(alias=artist_name, limit=10)
                    if alias_result['artist-list']:
                        for artist in alias_result['artist-list']:
                            if not self.is_tribute_or_cover_band(artist):
                                self.log(f"🎯 Found via alias search: {artist['name']} (formerly/aka {artist_name})")
                                return {
                                    'id': artist['id'],
                                    'name': artist['name'],
                                    'disambiguation': artist.get('disambiguation', ''),
                                    'type': artist.get('type', ''),
                                    'life_span': artist.get('life-span', {})
                                }
                except Exception as e:
                    self.log(f"⚠️ Alias search failed: {str(e)}")
            
            if exact_match:
                self.log(f"🎯 Found exact match: {exact_match['name']}")
                return {
                    'id': exact_match['id'],
                    'name': exact_match['name'],
                    'disambiguation': exact_match.get('disambiguation', ''),
                    'type': exact_match.get('type', ''),
                    'life_span': exact_match.get('life-span', {})
                }
            
            # Look for partial matches with score consideration
            if result['artist-list']:
                best_match = None
                best_score = 0
                
                for artist in result['artist-list']:
                    # Skip tribute bands and cover bands
                    if self.is_tribute_or_cover_band(artist):
                        continue
                        
                    score = int(artist.get('ext:score', 0))
                    name_similarity = self.calculate_name_similarity(artist_name, artist['name'])
                    
                    # Prefer higher scores and better name similarity
                    combined_score = score + (name_similarity * 100)
                    
                    self.log(f"🔍 Candidate: {artist['name']} (score: {score}, similarity: {name_similarity:.2f})")
                    
                    if combined_score > best_score:
                        best_score = combined_score
                        best_match = artist
                
                if best_match and best_score > 80:  # Higher threshold
                    self.log(f"🎯 Using best match: {best_match['name']} (score: {best_score})")
                    return {
                        'id': best_match['id'],
                        'name': best_match['name'],
                        'disambiguation': best_match.get('disambiguation', ''),
                        'type': best_match.get('type', ''),
                        'life_span': best_match.get('life-span', {})
                    }
            
            self.log(f"⚠️ No good matches found for '{artist_name}'")
            return None
                    
        except Exception as e:
            self.log(f"⚠️ MusicBrainz search failed: {str(e)}")
        
        return None
    
    def is_tribute_or_cover_band(self, artist):
        """Check if an artist is a tribute band or cover band"""
        name = artist['name'].lower()
        disambiguation = artist.get('disambiguation', '').lower()
        
        # Common tribute/cover band indicators
        tribute_indicators = [
            'tribute', 'cover', 'covers', 'karaoke', 'backing track', 
            'instrumental', 'piano version', 'acoustic version', 
            'string quartet', 'orchestra', 'symphony'
        ]
        
        for indicator in tribute_indicators:
            if indicator in name or indicator in disambiguation:
                return True
        
        return False
    
    def try_alternative_search(self, artist_name):
        """Try alternative search strategies for difficult cases"""
        try:
            # For artists like "Kanye West", try searching by different terms
            alternatives = []
            
            # Try with quotes
            alternatives.append(f'"{artist_name}"')
            
            # Try individual words
            words = artist_name.split()
            if len(words) > 1:
                alternatives.extend(words)
            
            # Try common variations
            if 'kanye' in artist_name.lower():
                alternatives.extend(['Ye', 'Kanye Omari West'])
            
            for alt_query in alternatives:
                try:
                    result = musicbrainzngs.search_artists(artist=alt_query, limit=10)
                    if result['artist-list']:
                        for artist in result['artist-list']:
                            if (not self.is_tribute_or_cover_band(artist) and
                                self.calculate_name_similarity(artist_name, artist['name']) > 0.6):
                                self.log(f"🎯 Found via alternative search: {artist['name']}")
                                return {
                                    'id': artist['id'],
                                    'name': artist['name'],
                                    'disambiguation': artist.get('disambiguation', ''),
                                    'type': artist.get('type', ''),
                                    'life_span': artist.get('life-span', {})
                                }
                except Exception:
                    continue
            
            return None
            
        except Exception:
            return None
    
    def calculate_name_similarity(self, name1, name2):
        """Calculate similarity between two artist names"""
        name1 = name1.lower().strip()
        name2 = name2.lower().strip()
        
        # Exact match
        if name1 == name2:
            return 1.0
        
        # Check if one contains the other
        if name1 in name2 or name2 in name1:
            return 0.8
        
        # Simple word overlap
        words1 = set(name1.split())
        words2 = set(name2.split())
        
        if not words1 or not words2:
            return 0.0
        
        overlap = len(words1.intersection(words2))
        total = len(words1.union(words2))
        
        return overlap / total if total > 0 else 0.0
    
    def get_artist_albums(self, artist_id):
        """Get all studio albums for an artist"""
        try:
            result = musicbrainzngs.browse_releases(
                artist=artist_id,
                release_type=['album'],
                release_status=['official'],
                limit=100
            )
            
            albums = []
            seen_titles = set()  # Avoid duplicates
            
            for release in result['release-list']:
                title = release['title']
                
                # Skip duplicates and common non-studio album indicators
                if (title.lower() in seen_titles or 
                    any(word in title.lower() for word in ['live', 'remix', 'compilation', 'greatest hits', 'best of'])):
                    continue
                
                albums.append({
                    'id': release['id'],
                    'title': title,
                    'release_date': release.get('date'),
                    'country': release.get('country'),
                    'status': release.get('status'),
                    'packaging': release.get('packaging')
                })
                seen_titles.add(title.lower())
            
            # Sort by release date
            albums.sort(key=lambda x: x.get('release_date', '9999'))
            self.log(f"🎵 Found {len(albums)} unique albums after filtering")
            return albums
            
        except Exception as e:
            self.log(f"⚠️ Failed to get albums: {str(e)}")
            return []
    
    def get_album_tracks(self, album_id):
        """Get track listing for an album"""
        try:
            result = musicbrainzngs.get_release_by_id(
                album_id,
                includes=['recordings', 'media']
            )
            
            tracks = []
            if 'medium-list' in result['release']:
                for medium in result['release']['medium-list']:
                    if 'track-list' in medium:
                        for track in medium['track-list']:
                            recording = track.get('recording', {})
                            tracks.append({
                                'title': recording.get('title', track.get('title')),
                                'number': track.get('number'),
                                'duration': recording.get('length'),
                                'id': recording.get('id')
                            })
            
            return tracks
            
        except Exception as e:
            self.log(f"⚠️ Failed to get tracks: {str(e)}")
            return []
    
    def get_track_lyrics(self, artist_name, track_title):
        """Attempt to get lyrics for a track"""
        try:
            # Use the lyrics scraper
            lyrics_result = self.lyrics_scraper.search_lyrics(artist_name, track_title)
            
            if lyrics_result and lyrics_result.get('lyrics'):
                return {
                    'text': lyrics_result['lyrics'],
                    'source': lyrics_result.get('source', 'unknown'),
                    'collection_timestamp': datetime.now().isoformat()
                }
            
            return None
            
        except Exception as e:
            self.log(f"⚠️ Error fetching lyrics for {track_title}: {str(e)}")
            return None
    
    def collect_bio_data(self, artist_name, options):
        """Collect biographical data from Wikipedia and other sources"""
        bio_data = {
            'artist': artist_name,
            'collection_timestamp': datetime.now().isoformat(),
            'sources': []
        }
        
        try:
            # Wikipedia data
            self.log("📖 Searching Wikipedia...")
            wiki_data = self.get_wikipedia_data(artist_name)
            if wiki_data:
                bio_data['sources'].append(wiki_data)
            
            # Additional biographical sources could be added here
            
            return bio_data
            
        except Exception as e:
            self.log(f"❌ Error collecting bio data: {str(e)}")
            return None
    
    def get_wikipedia_data(self, artist_name):
        """Get Wikipedia articles about the artist"""
        try:
            # Initialize Wikipedia API with proper user agent
            wiki_wiki = wikipedia.Wikipedia(
                language='en',
                user_agent='ArtistDataCollector/1.0 (Educational/Research Purpose)'
            )
            
            # Search for the artist
            page_py = wiki_wiki.page(artist_name)
            
            if not page_py.exists():
                self.log("❌ No Wikipedia articles found")
                return None
            
            wiki_data = {
                'source': 'wikipedia',
                'articles': []
            }
            
            try:
                self.log(f"📄 Processing Wikipedia article: {page_py.title}")
                
                article_data = {
                    'title': page_py.title,
                    'url': page_py.fullurl,
                    'summary': page_py.summary[:1000] if page_py.summary else '',  # Limit summary
                    'content': page_py.text[:10000] if page_py.text else '',  # Limit content
                    'categories': list(page_py.categories.keys())[:20] if page_py.categories else [],  # Limit categories
                    'links': list(page_py.links.keys())[:50] if page_py.links else [],  # Limit links
                    'collection_timestamp': datetime.now().isoformat()
                }
                
                wiki_data['articles'].append(article_data)
                self.log(f"✅ Collected Wikipedia article: {page_py.title}")
                
            except Exception as e:
                self.log(f"⚠️ Error processing Wikipedia page: {str(e)}")
            
            return wiki_data if wiki_data['articles'] else None
            
        except Exception as e:
            self.log(f"❌ Wikipedia search failed: {str(e)}")
            return None
    
    def format_timestamp(self, date_string):
        """Format a date string into a standardized timestamp"""
        if not date_string:
            return None
        
        try:
            # Try to parse the date
            parsed_date = parse_date(date_string)
            return parsed_date.isoformat()
        except:
            # If parsing fails, return the original string
            return date_string
    
    def save_lyrics_data(self, artist_name, lyrics_data, options):
        """Save lyrics data to a training file"""
        try:
            output_dir = options.get('output_dir', os.getcwd())
            filename = f"{self.sanitize_filename(artist_name)}_lyrics_training.json"
            filepath = os.path.join(output_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(lyrics_data, f, indent=2, ensure_ascii=False)
            
            self.log(f"💾 Lyrics data saved to: {filename}")
            return filepath
            
        except Exception as e:
            self.log(f"❌ Failed to save lyrics data: {str(e)}")
            return None
    
    def save_bio_data(self, artist_name, bio_data, options):
        """Save biographical data to a training file"""
        try:
            output_dir = options.get('output_dir', os.getcwd())
            filename = f"{self.sanitize_filename(artist_name)}_bio_training.json"
            filepath = os.path.join(output_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(bio_data, f, indent=2, ensure_ascii=False)
            
            self.log(f"💾 Bio data saved to: {filename}")
            return filepath
            
        except Exception as e:
            self.log(f"❌ Failed to save bio data: {str(e)}")
            return None
    
    def create_combined_training_file(self, artist_name, all_data, options):
        """Create a combined training file with all collected data"""
        try:
            output_dir = options.get('output_dir', os.getcwd())
            filename = f"{self.sanitize_filename(artist_name)}_complete_training.json"
            filepath = os.path.join(output_dir, filename)
            
            combined_data = {
                'artist': artist_name,
                'collection_timestamp': datetime.now().isoformat(),
                'data_types': list(all_data.keys()),
                'metadata': {
                    'include_timestamps': options.get('include_timestamps', True),
                    'include_album_titles': options.get('include_album_titles', True),
                    'collector_version': '1.0'
                },
                'data': all_data
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(combined_data, f, indent=2, ensure_ascii=False)
            
            self.log(f"💾 Combined training data saved to: {filename}")
            return filepath
            
        except Exception as e:
            self.log(f"❌ Failed to save combined data: {str(e)}")
            return None
    
    def sanitize_filename(self, filename):
        """Sanitize a string for use as a filename"""
        # Remove or replace invalid characters
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        # Remove multiple underscores
        filename = re.sub(r'_+', '_', filename)
        # Trim and remove leading/trailing underscores
        filename = filename.strip('_')
        return filename
