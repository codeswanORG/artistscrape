#!/usr/bin/env python3
"""
Quick test script to verify MusicBrainz artist search improvements
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data_collector import ArtistDataCollector

def test_artist_search():
    """Test the improved artist search"""
    collector = ArtistDataCollector()
    
    # Set up logging
    def log_callback(message):
        print(message)
    
    collector.set_progress_callback(log_callback)
    
    # Test artists
    test_artists = [
        "Kanye West",
        "Taylor Swift", 
        "The Beatles",
        "Drake",
        "Eminem"
    ]
    
    print("🔍 Testing MusicBrainz Artist Search\n")
    
    for artist_name in test_artists:
        print(f"Testing: {artist_name}")
        print("-" * 40)
        
        try:
            artist_info = collector.get_musicbrainz_artist(artist_name)
            
            if artist_info:
                print(f"✅ Found: {artist_info['name']}")
                print(f"   ID: {artist_info['id']}")
                print(f"   Type: {artist_info.get('type', 'Unknown')}")
                print(f"   Disambiguation: {artist_info.get('disambiguation', 'None')}")
                
                # Try to get a few albums
                albums = collector.get_artist_albums(artist_info['id'])
                print(f"   Albums found: {len(albums)}")
                if albums:
                    for i, album in enumerate(albums[:3]):  # Show first 3
                        print(f"   • {album['title']} ({album.get('release_date', 'No date')})")
                        if i >= 2:  # Limit to first 3
                            break
                    if len(albums) > 3:
                        print(f"   ... and {len(albums) - 3} more albums")
                        
            else:
                print(f"❌ No suitable match found for {artist_name}")
                
        except Exception as e:
            print(f"❌ Error: {str(e)}")
        
        print()

if __name__ == "__main__":
    test_artist_search()
