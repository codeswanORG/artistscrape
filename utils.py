"""
Utility functions for data processing and formatting
"""

import json
import re
from datetime import datetime, date
from typing import Dict, List, Any, Optional


class DataFormatter:
    """Handles formatting data for LLM training"""
    
    @staticmethod
    def format_for_llm_training(data: Dict[str, Any], data_type: str) -> Dict[str, Any]:
        """Format collected data for LLM training"""
        
        if data_type == 'lyrics':
            return DataFormatter.format_lyrics_for_training(data)
        elif data_type == 'bio':
            return DataFormatter.format_bio_for_training(data)
        else:
            return data
    
    @staticmethod
    def format_lyrics_for_training(lyrics_data: Dict[str, Any]) -> Dict[str, Any]:
        """Format lyrics data specifically for LLM training"""
        training_data = {
            'type': 'music_training_data',
            'artist': lyrics_data.get('artist'),
            'collection_timestamp': lyrics_data.get('collection_timestamp'),
            'training_examples': []
        }
        
        for album in lyrics_data.get('albums', []):
            album_context = {
                'album_title': album.get('title'),
                'release_date': album.get('release_date'),
                'release_timestamp': album.get('release_timestamp')
            }
            
            for track in album.get('tracks', []):
                if track.get('lyrics'):
                    training_example = {
                        'context': {
                            'artist': lyrics_data.get('artist'),
                            'album': album.get('title'),
                            'track': track.get('title'),
                            'track_number': track.get('track_number'),
                            'release_date': album.get('release_date'),
                            'duration': track.get('duration')
                        },
                        'content': {
                            'type': 'song_lyrics',
                            'lyrics': track['lyrics'].get('text') if isinstance(track['lyrics'], dict) else track['lyrics'],
                            'source': track['lyrics'].get('source') if isinstance(track['lyrics'], dict) else 'unknown'
                        },
                        'metadata': {
                            'collection_timestamp': track['lyrics'].get('collection_timestamp') if isinstance(track['lyrics'], dict) else None,
                            'data_quality': DataFormatter.assess_lyrics_quality(track['lyrics'])
                        }
                    }
                    
                    training_data['training_examples'].append(training_example)
        
        return training_data
    
    @staticmethod
    def format_bio_for_training(bio_data: Dict[str, Any]) -> Dict[str, Any]:
        """Format biographical data for LLM training"""
        training_data = {
            'type': 'biography_training_data',
            'artist': bio_data.get('artist'),
            'collection_timestamp': bio_data.get('collection_timestamp'),
            'training_examples': []
        }
        
        for source in bio_data.get('sources', []):
            if source.get('source') == 'wikipedia':
                for article in source.get('articles', []):
                    # Create training examples from different parts of the article
                    
                    # Summary example
                    if article.get('summary'):
                        training_data['training_examples'].append({
                            'context': {
                                'artist': bio_data.get('artist'),
                                'source': 'wikipedia',
                                'article_title': article.get('title'),
                                'article_url': article.get('url'),
                                'content_type': 'summary'
                            },
                            'content': {
                                'type': 'biographical_summary',
                                'text': article['summary']
                            },
                            'metadata': {
                                'collection_timestamp': article.get('collection_timestamp'),
                                'word_count': len(article['summary'].split()) if article.get('summary') else 0
                            }
                        })
                    
                    # Full content example (chunked if too long)
                    if article.get('content'):
                        content_chunks = DataFormatter.chunk_text(article['content'], max_words=1000)
                        for i, chunk in enumerate(content_chunks):
                            training_data['training_examples'].append({
                                'context': {
                                    'artist': bio_data.get('artist'),
                                    'source': 'wikipedia',
                                    'article_title': article.get('title'),
                                    'article_url': article.get('url'),
                                    'content_type': 'full_article',
                                    'chunk_index': i,
                                    'total_chunks': len(content_chunks)
                                },
                                'content': {
                                    'type': 'biographical_content',
                                    'text': chunk
                                },
                                'metadata': {
                                    'collection_timestamp': article.get('collection_timestamp'),
                                    'word_count': len(chunk.split())
                                }
                            })
        
        return training_data
    
    @staticmethod
    def assess_lyrics_quality(lyrics_data: Any) -> str:
        """Assess the quality of lyrics data"""
        if not lyrics_data:
            return 'missing'
        
        lyrics_text = lyrics_data.get('text') if isinstance(lyrics_data, dict) else str(lyrics_data)
        
        if not lyrics_text or len(lyrics_text.strip()) < 50:
            return 'poor'
        
        # Check for various quality indicators
        lines = lyrics_text.split('\n')
        if len(lines) < 5:
            return 'poor'
        
        # Check for repetitive content (might indicate scraping errors)
        unique_lines = set(line.strip() for line in lines if line.strip())
        if len(unique_lines) < len(lines) * 0.3:
            return 'medium'
        
        # Check for typical lyrics patterns
        has_verses = any('verse' in line.lower() for line in lines)
        has_chorus = any('chorus' in line.lower() for line in lines)
        has_bridge = any('bridge' in line.lower() for line in lines)
        
        if has_verses or has_chorus or has_bridge:
            return 'high'
        
        return 'medium'
    
    @staticmethod
    def chunk_text(text: str, max_words: int = 1000) -> List[str]:
        """Split text into chunks of maximum word count"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), max_words):
            chunk = ' '.join(words[i:i + max_words])
            chunks.append(chunk)
        
        return chunks
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Clean text for training purposes"""
        if not text:
            return ''
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove or fix common encoding issues
        text = text.replace("'", "'").replace(""", '"').replace(""", '"')
        
        # Remove excessive punctuation
        text = re.sub(r'[.]{3,}', '...', text)
        text = re.sub(r'[!]{2,}', '!', text)
        text = re.sub(r'[?]{2,}', '?', text)
        
        return text.strip()


class TimestampUtils:
    """Utilities for handling timestamps and dates"""
    
    @staticmethod
    def parse_flexible_date(date_string: str) -> Optional[datetime]:
        """Parse dates in various formats"""
        if not date_string:
            return None
        
        # Common date formats
        formats = [
            '%Y-%m-%d',
            '%Y-%m',
            '%Y',
            '%d-%m-%Y',
            '%m-%d-%Y',
            '%B %d, %Y',
            '%B %Y',
            '%d %B %Y',
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_string.strip(), fmt)
            except ValueError:
                continue
        
        return None
    
    @staticmethod
    def format_timestamp_for_training(timestamp: Any) -> str:
        """Format timestamp for training data"""
        if isinstance(timestamp, datetime):
            return timestamp.isoformat()
        elif isinstance(timestamp, date):
            return datetime.combine(timestamp, datetime.min.time()).isoformat()
        elif isinstance(timestamp, str):
            parsed = TimestampUtils.parse_flexible_date(timestamp)
            if parsed:
                return parsed.isoformat()
            return timestamp
        else:
            return str(timestamp) if timestamp else None
    
    @staticmethod
    def extract_year_from_date(date_string: str) -> Optional[int]:
        """Extract year from various date formats"""
        if not date_string:
            return None
        
        # Try to find a 4-digit year
        year_match = re.search(r'\b(19|20)\d{2}\b', date_string)
        if year_match:
            return int(year_match.group())
        
        return None


class ValidationUtils:
    """Utilities for validating collected data"""
    
    @staticmethod
    def validate_artist_data(data: Dict[str, Any]) -> Dict[str, List[str]]:
        """Validate collected artist data and return issues"""
        issues = {'errors': [], 'warnings': []}
        
        if not data.get('artist'):
            issues['errors'].append('Missing artist name')
        
        if 'lyrics' in data:
            lyrics_issues = ValidationUtils.validate_lyrics_data(data['lyrics'])
            issues['errors'].extend(lyrics_issues['errors'])
            issues['warnings'].extend(lyrics_issues['warnings'])
        
        if 'bio' in data:
            bio_issues = ValidationUtils.validate_bio_data(data['bio'])
            issues['errors'].extend(bio_issues['errors'])
            issues['warnings'].extend(bio_issues['warnings'])
        
        return issues
    
    @staticmethod
    def validate_lyrics_data(lyrics_data: Dict[str, Any]) -> Dict[str, List[str]]:
        """Validate lyrics data"""
        issues = {'errors': [], 'warnings': []}
        
        if not lyrics_data.get('albums'):
            issues['warnings'].append('No albums found in lyrics data')
        else:
            album_count = len(lyrics_data['albums'])
            if album_count == 0:
                issues['warnings'].append('Empty albums list')
            elif album_count > 50:
                issues['warnings'].append(f'Large number of albums ({album_count}) - consider filtering')
        
        return issues
    
    @staticmethod
    def validate_bio_data(bio_data: Dict[str, Any]) -> Dict[str, List[str]]:
        """Validate biographical data"""
        issues = {'errors': [], 'warnings': []}
        
        if not bio_data.get('sources'):
            issues['warnings'].append('No biographical sources found')
        
        return issues
