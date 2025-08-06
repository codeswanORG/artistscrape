#!/usr/bin/env python3
"""
Example script demonstrating how to use the Artist Data Collector programmatically
"""

import os
import json
from data_collector import ArtistDataCollector


def demo_collection(artist_name="The Beatles"):
    """Demonstrate the collection process"""
    print(f"🎵 Demo: Collecting data for {artist_name}")
    print("=" * 50)
    
    # Create collector instance
    collector = ArtistDataCollector()
    
    # Set up progress callback
    def progress_callback(message):
        print(f"📢 {message}")
    
    collector.set_progress_callback(progress_callback)
    
    # Configure collection options
    options = {
        'collect_lyrics': True,
        'collect_bio': True,
        'include_timestamps': True,
        'include_album_titles': True,
        'output_dir': './demo_output'
    }
    
    # Create output directory
    os.makedirs(options['output_dir'], exist_ok=True)
    
    try:
        # Run collection
        result = collector.collect_artist_data(artist_name, options)
        
        if result['success']:
            print("\n✅ Collection completed successfully!")
            print(f"📁 Files created:")
            for file_path in result.get('files_created', []):
                print(f"   • {os.path.basename(file_path)}")
                
            # Display some sample data
            if result.get('data'):
                print(f"\n📊 Data Summary:")
                
                if 'lyrics' in result['data']:
                    lyrics_data = result['data']['lyrics']
                    album_count = len(lyrics_data.get('albums', []))
                    print(f"   • Albums: {album_count}")
                    
                    total_tracks = sum(len(album.get('tracks', [])) for album in lyrics_data.get('albums', []))
                    print(f"   • Total tracks: {total_tracks}")
                    
                    tracks_with_lyrics = sum(
                        len([track for track in album.get('tracks', []) if track.get('lyrics')])
                        for album in lyrics_data.get('albums', [])
                    )
                    print(f"   • Tracks with lyrics: {tracks_with_lyrics}")
                
                if 'bio' in result['data']:
                    bio_data = result['data']['bio']
                    source_count = len(bio_data.get('sources', []))
                    print(f"   • Biographical sources: {source_count}")
                    
                    if bio_data.get('sources'):
                        for source in bio_data['sources']:
                            if source.get('source') == 'wikipedia':
                                article_count = len(source.get('articles', []))
                                print(f"   • Wikipedia articles: {article_count}")
        
        else:
            print(f"❌ Collection failed: {result.get('error', 'Unknown error')}")
    
    except KeyboardInterrupt:
        print("\n⏹️ Collection interrupted by user")
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")


def show_sample_output():
    """Show what the training data looks like"""
    print("\n📋 Sample Training Data Structure:")
    print("=" * 40)
    
    sample_lyrics = {
        "type": "music_training_data",
        "artist": "Sample Artist",
        "collection_timestamp": "2025-08-06T12:00:00",
        "training_examples": [
            {
                "context": {
                    "artist": "Sample Artist",
                    "album": "Sample Album",
                    "track": "Sample Song",
                    "track_number": 1,
                    "release_date": "1980-12-08",
                    "duration": 240000
                },
                "content": {
                    "type": "song_lyrics",
                    "lyrics": "Sample lyrics content...",
                    "source": "lyrics_website"
                },
                "metadata": {
                    "collection_timestamp": "2025-08-06T12:00:00",
                    "data_quality": "high"
                }
            }
        ]
    }
    
    print("Lyrics Training Data:")
    print(json.dumps(sample_lyrics, indent=2))
    
    sample_bio = {
        "type": "biography_training_data",
        "artist": "Sample Artist",
        "collection_timestamp": "2025-08-06T12:00:00",
        "training_examples": [
            {
                "context": {
                    "artist": "Sample Artist",
                    "source": "wikipedia",
                    "article_title": "Sample Artist",
                    "content_type": "summary"
                },
                "content": {
                    "type": "biographical_summary",
                    "text": "Sample biographical information..."
                },
                "metadata": {
                    "collection_timestamp": "2025-08-06T12:00:00",
                    "word_count": 50
                }
            }
        ]
    }
    
    print("\nBiographical Training Data:")
    print(json.dumps(sample_bio, indent=2))


if __name__ == "__main__":
    print("🎵 Artist Data Collector Demo")
    print("=" * 50)
    
    choice = input("Choose an option:\n1. Run demo collection\n2. Show sample output format\n3. Both\nEnter choice (1-3): ").strip()
    
    if choice in ['1', '3']:
        artist = input("\nEnter artist name (or press Enter for 'The Beatles'): ").strip()
        if not artist:
            artist = "The Beatles"
        demo_collection(artist)
    
    if choice in ['2', '3']:
        show_sample_output()
    
    print("\n🎉 Demo completed!")
    print("Run 'python main.py' to use the GUI application.")
