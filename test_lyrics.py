#!/usr/bin/env python3

"""
Quick test of the lyrics scraper functionality
"""

from lyrics_scraper import LyricsScraper
import json

def test_lyrics_scraper():
    scraper = LyricsScraper()
    
    # Test with a well-known song
    print("Testing lyrics scraper...")
    
    test_cases = [
        ("Kanye West", "Gold Digger"),
        ("Kanye West", "Stronger"),
        ("Kanye West", "Jesus Walks")
    ]
    
    for artist, song in test_cases:
        print(f"\nTesting: {artist} - {song}")
        result = scraper.search_lyrics(artist, song)
        
        if result:
            print(f"✅ Found lyrics from {result['source']}")
            lyrics_preview = result['lyrics'][:200] + "..." if len(result['lyrics']) > 200 else result['lyrics']
            print(f"Preview: {lyrics_preview}")
        else:
            print("❌ No lyrics found")

if __name__ == "__main__":
    test_lyrics_scraper()
