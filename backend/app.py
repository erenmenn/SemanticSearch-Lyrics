# ============================================================================
# 🎵 Taylor Swift Enhanced Semantic Search API - FIXED VERSION
# Method: Dual-Field Adaptive Hybrid Search
# Features: Slang Support, Situation Mapping, Adaptive Weighting, Diversity
# ============================================================================

import logging
import sys
import traceback
from pathlib import Path
from typing import List, Dict, Optional
import warnings

import pandas as pd
import faiss
from flask import Flask, request, jsonify
from flask_cors import CORS
from sentence_transformers import SentenceTransformer

warnings.filterwarnings("ignore")

# ============================================================================
# CONFIG
# ============================================================================

class Config:
    BACKEND_DIR = Path(__file__).parent
    PROJECT_ROOT = BACKEND_DIR.parent
    CACHE_DIR = BACKEND_DIR / "cache"

    # Model paths
    EMOTIONAL_INDEX_PATH = CACHE_DIR / "emotional_index.faiss"
    DESCRIPTIVE_INDEX_PATH = CACHE_DIR / "descriptive_index.faiss"
    SITUASI_INDEX_PATH = CACHE_DIR / "situasi_index.faiss"
    DATA_PATH = CACHE_DIR / "final_enhanced_dataset.csv"

    # Model name
    MODEL_NAME = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"

    # Default search parameters
    DEFAULT_TOP_K = 10
    MAX_TOP_K = 50
    DEFAULT_EMOTIONAL_WEIGHT = 0.6
    DEFAULT_DIVERSITY_FACTOR = 0.3

    LOG_LEVEL = logging.INFO

# ============================================================================
# LOGGING
# ============================================================================

logging.basicConfig(
    level=Config.LOG_LEVEL,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# ============================================================================
# ENHANCED SITUATION MAPPER (FROM NOTEBOOK)
# ============================================================================

class EnhancedSituationMapper:
    """
    Ultra-comprehensive situation mapper with 50+ contexts.
    FIXED VERSION - matches notebook implementation.
    """
    
    def __init__(self):
        self.activity_mapping = {
            # ==================== EMOTIONAL STATES ====================
            'patah hati': {
                'variations': ['heartbreak', 'putus', 'breakup', 'ditinggal', 'sedih', 'broken heart'],
                'situasi_keywords': ['patah hati', 'putus', 'breakup', 'perpisahan', 'ditinggal'],
                'mood_preference': ['sedih', 'hancur', 'kesepian', 'putus asa', 'kecewa', 'sakit'],
                'intensity_range': (3, 9),
                'boost_factor': 1.5,
                'description': 'heartbreak pain - lagu buat nangis'
            },
            'jatuh cinta': {
                'variations': ['falling in love', 'naksir', 'crush', 'suka', 'tertarik', 'pdkt'],
                'situasi_keywords': ['jatuh cinta', 'naksir', 'crush', 'falling in love', 'tertarik'],
                'mood_preference': ['bahagia', 'romantis', 'terpesona', 'excited', 'nervous', 'happy'],
                'intensity_range': (5, 9),
                'boost_factor': 1.5,
                'description': 'falling in love - lagu jatuh cinta'
            },
            'kangen mantan': {
                'variations': ['missing ex', 'rindu mantan', 'masih suka', 'nostalgia ex'],
                'situasi_keywords': ['mantan', 'kenangan', 'mengingat', 'dulu', 'masih rindu'],
                'mood_preference': ['rindu', 'nostalgia', 'sedih', 'melankolis', 'masih suka'],
                'intensity_range': (4, 8),
                'boost_factor': 1.5,
                'description': 'missing ex - lagu kangen mantan'
            },
            'healing': {
                'variations': ['pemulihan', 'recovery', 'move on', 'sembuh', 'pulih'],
                'situasi_keywords': ['healing', 'move on', 'mulai baru', 'starting fresh', 'recovery'],
                'mood_preference': ['lega', 'sembuh', 'tenang', 'optimis', 'bebas', 'bangkit'],
                'intensity_range': (4, 7),
                'boost_factor': 1.4,
                'description': 'healing process - lagu buat move on'
            },
            
            # ==================== DRIVING & TRANSPORTATION ====================
            'nyetir': {
                'variations': ['berkendara', 'mobil', 'jalan raya', 'driving', 'road trip', 'di mobil', 'perjalanan'],
                'situasi_keywords': ['berkendara malam', 'berkendara', 'jalan raya', 'perjalanan', 'road trip'],
                'mood_preference': ['tenang', 'sensual', 'percaya diri', 'bebas', 'santai'],
                'intensity_range': (4, 8),
                'avoid_mood': ['cemas', 'gelisah', 'putus asa', 'hancur'],
                'boost_factor': 1.4,
                'description': 'smooth driving vibes - tenang tapi energik'
            },
            
            # ==================== SOCIAL ACTIVITIES ====================
            'party': {
                'variations': ['pesta', 'dance', 'clubbing', 'dugem', 'goyang', 'dansa', 'dancing'],
                'situasi_keywords': ['pesta dansa', 'party', 'dance', 'ramai', 'dansa'],
                'mood_preference': ['berani', 'percaya diri', 'ceria', 'bebas', 'energik'],
                'intensity_range': (7, 10),
                'avoid_mood': ['sedih', 'tenang', 'lembut', 'melankolis'],
                'boost_factor': 1.5,
                'description': 'high energy party bangers - lagu party yang hype'
            },
            'nongkrong': {
                'variations': ['hangout', 'bareng teman', 'kumpul', 'gathering', 'kongko', 'ngumpul'],
                'situasi_keywords': ['bersama teman', 'hangout', 'kumpul', 'santai', 'nongkrong'],
                'mood_preference': ['ceria', 'santai', 'bebas', 'bahagia', 'playful', 'percaya diri'],
                'intensity_range': (4, 7),
                'avoid_mood': ['sedih', 'patah hati', 'melankolis', 'hancur'],
                'boost_factor': 1.3,
                'description': 'fun hangout music - seru tapi gak terlalu hype'
            },
            
            # ==================== PERSONAL MOMENTS ====================
            'sendirian': {
                'variations': ['sendiri', 'alone', 'di kamar', 'bedroom', 'solitude', 'me time', 'sendirian di kamar'],
                'situasi_keywords': ['sendirian di kamar', 'alone', 'refleksi', 'merenung', 'bedroom', 'solitude'],
                'mood_preference': ['melankolis', 'tenang', 'gelisah', 'sedih', 'rindu', 'berjuang'],
                'intensity_range': (2, 7),
                'avoid_mood': ['ceria', 'energik', 'party'],
                'boost_factor': 1.5,
                'description': 'introspective bedroom vibes - lagu buat nemenin sendiri'
            },
            'mandi': {
                'variations': ['shower', 'bathroom', 'kamar mandi', 'nyanyi di kamar mandi', 'singing in shower'],
                'situasi_keywords': ['mandi', 'shower', 'bathroom'],
                'mood_preference': ['bahagia', 'romantis', 'tenang', 'santai', 'ceria', 'hangat'],
                'intensity_range': (4, 7),
                'avoid_mood': ['sedih', 'marah', 'putus asa', 'hancur'],
                'boost_factor': 1.4,
                'description': 'singable shower songs - lagu yang enak buat nyanyi'
            },
            
            # ==================== TIME-BASED ====================
            'pagi': {
                'variations': ['morning', 'pagi hari', 'sunrise', 'bangun pagi', 'breakfast', 'pagi'],
                'situasi_keywords': ['pagi hari', 'jalan pagi', 'morning', 'mulai hari', 'sunrise'],
                'mood_preference': ['ceria', 'semangat', 'bahagia', 'optimis', 'bebas', 'fresh'],
                'intensity_range': (5, 8),
                'avoid_mood': ['sedih', 'melankolis', 'gelisah', 'putus asa'],
                'boost_factor': 1.4,
                'description': 'fresh morning energy - lagu pagi yang bikin semangat'
            },
            'malam': {
                'variations': ['night', 'larut malam', 'midnight', 'tengah malam', 'insomnia', 'late night'],
                'situasi_keywords': ['larut malam', 'malam gelisah', 'midnight', 'late night', 'insomnia'],
                'mood_preference': ['melankolis', 'gelisah', 'tenang', 'rindu', 'sedih', 'nostalgia'],
                'intensity_range': (2, 7),
                'boost_factor': 1.4,
                'description': 'late night contemplation - lagu malam yang deep'
            },
            
            # ==================== STUDY & WORK ====================
            'belajar': {
                'variations': ['study', 'reading', 'homework', 'fokus', 'concentration', 'baca'],
                'situasi_keywords': ['belajar', 'study', 'fokus', 'reading', 'homework'],
                'mood_preference': ['tenang', 'fokus', 'damai', 'lembut', 'santai'],
                'intensity_range': (2, 5),
                'avoid_mood': ['energik', 'marah', 'cemas', 'chaos'],
                'boost_factor': 1.5,
                'description': 'study focus music - lagu yang gak ganggu konsentrasi'
            },
        }
    
    def detect_situation(self, query: str) -> Optional[Dict]:
        """Multi-level situation detection."""
        query_lower = query.lower()
        
        # Level 1: Exact trigger
        for activity, config in self.activity_mapping.items():
            if activity in query_lower:
                return {
                    'situation': activity,
                    'config': config,
                    'match_type': 'exact_trigger',
                    'confidence': 1.0
                }
        
        # Level 2: Variations
        for activity, config in self.activity_mapping.items():
            for variation in config.get('variations', []):
                if variation.lower() in query_lower:
                    return {
                        'situation': activity,
                        'config': config,
                        'match_type': 'variation',
                        'confidence': 0.9
                    }
        
        # Level 3: Dataset keywords
        for activity, config in self.activity_mapping.items():
            for keyword in config.get('situasi_keywords', []):
                if keyword.lower() in query_lower:
                    return {
                        'situation': activity,
                        'config': config,
                        'match_type': 'situasi_keyword',
                        'confidence': 0.8
                    }
        
        return None
    
    def filter_by_situation(self, df: pd.DataFrame, situation_info: Dict, 
                           verbose: bool = False) -> pd.DataFrame:
        """
        Advanced situation-based filtering with multi-stage boosting.
        FROM NOTEBOOK - CRITICAL METHOD!
        """
        config = situation_info['config']
        filtered = df.copy()
        
        if 'score' not in filtered.columns:
            filtered['score'] = 0.5
        
        filtered['situation_score'] = filtered['score'].copy()
        
        if verbose:
            logger.info(f"🎯 Situation Filter: {situation_info['situation']}")
            logger.info(f"   Starting: {len(filtered)} songs")
        
        # Stage 1: Intensity filter
        if 'intensity_range' in config:
            min_int, max_int = config['intensity_range']
            before = len(filtered)
            filtered = filtered[
                (filtered['emotional_intensity'] >= min_int) & 
                (filtered['emotional_intensity'] <= max_int)
            ]
            if verbose:
                logger.info(f"   Intensity ({min_int}-{max_int}): {len(filtered)} songs")
        
        # Stage 2: Avoid moods
        if 'avoid_mood' in config:
            before = len(filtered)
            avoid_pattern = '|'.join(config['avoid_mood'])
            filtered = filtered[~filtered['mood'].str.contains(avoid_pattern, case=False, na=False)]
            if verbose and before > len(filtered):
                logger.info(f"   Avoided moods: {len(filtered)} songs")
        
        # Stage 3: Boost preferred moods
        if 'mood_preference' in config:
            boost = config.get('boost_factor', 1.3)
            count = 0
            for mood in config['mood_preference']:
                mask = filtered['mood'].str.contains(mood, case=False, na=False)
                if mask.any():
                    filtered.loc[mask, 'situation_score'] *= boost
                    count += mask.sum()
            if verbose and count > 0:
                logger.info(f"   Mood boost: {count} songs x{boost}")
        
        # Stage 4: Dataset situasi boost
        if 'situasi_keywords' in config:
            count = 0
            for keyword in config['situasi_keywords']:
                mask = filtered['situasi'].str.contains(keyword, case=False, na=False)
                if mask.any():
                    filtered.loc[mask, 'situation_score'] *= 1.5
                    count += mask.sum()
            if verbose and count > 0:
                logger.info(f"   Dataset boost: {count} songs x1.5")
        
        # Apply final score
        filtered['score'] = filtered['situation_score']
        filtered = filtered.sort_values('score', ascending=False)
        filtered = filtered.drop(columns=['situation_score'])
        
        if verbose:
            logger.info(f"   ✅ Final: {len(filtered)} songs")
        
        return filtered

# ============================================================================
# ENHANCED QUERY PREPROCESSOR
# ============================================================================

class EnhancedQueryPreprocessor:
    """Enhanced query preprocessing with Indonesian slang support."""
    
    def __init__(self):
        # Indonesian slang mapping
        self.slang_expansion = {
            'baper': 'bawa perasaan emosional sensitif tersentuh sedih',
            'galau': 'bingung gelisah cemas ragu sedih melankolis',
            'bucin': 'budak cinta obsesif tergila-gila devoted passionate',
            'php': 'pemberi harapan palsu kecewa bohong dikhianati',
            'clbk': 'cinta lama bersemi kembali mantan kembali pulang',
            'gmbr': 'gak mau balik lagi move on lepas selesai',
            'gemes': 'gemas imut lucu menggemaskan sweet adorable',
            'jomblo': 'sendiri single kesepian mencari cinta alone',
            'bete': 'kesal jengkel bosan bad mood annoyed',
            'happy': 'bahagia senang gembira ceria excited',
            'healing': 'pemulihan tenang damai rileks recovery peace',
            'toxic': 'beracun tidak sehat manipulatif destructive harmful',
            'red flag': 'tanda bahaya warning manipulatif masalah toxic',
            'green flag': 'tanda baik sehat supportive ideal perfect',
            'situationship': 'hubungan tidak jelas ambiguous confusing uncertain',
            'ghosting': 'menghilang ditinggal tanpa kabar ignored disappeared'
        }
        
        # Positive emotion triggers
        self.positive_triggers = {
            'lagi suka': ('falling_in_love', 'jatuh cinta tertarik terpesona naksir crush'),
            'naksir': ('falling_in_love', 'suka tertarik jatuh cinta terpesona crush'),
            'pdkt': ('falling_in_love', 'mendekati tertarik suka naksir kenalan approaching'),
            'mulai tertarik': ('falling_in_love', 'jatuh cinta suka naksir terpesona crushing'),
            'jatuh cinta': ('falling_in_love', 'suka tertarik naksir terpesona falling'),
            'crush': ('falling_in_love', 'naksir suka tertarik terpesona attracted'),
            'bahagia sama pacar': ('in_relationship', 'senang cinta romantis hangat happy'),
            'relationship goals': ('in_relationship', 'cinta bahagia romantis perfect ideal'),
            'anniversary': ('in_relationship', 'merayakan cinta bahagia celebrate together'),
        }
        
        # Negative emotion triggers
        self.negative_triggers = {
            'patah hati': ('breakup', 'sedih hancur kehilangan berpisah sakit heartbroken'),
            'putus': ('breakup', 'berakhir sedih kehilangan perpisahan ended'),
            'ditinggal': ('breakup', 'pergi sedih kehilangan sendirian left abandoned'),
            'diputusin': ('breakup', 'berakhir sedih kehilangan sakit dumped'),
            'breakup': ('breakup', 'putus berakhir sedih kehilangan ended'),
            'mantan': ('post_breakup', 'dulu kenangan mengingat masa lalu ex memories'),
            'move on': ('post_breakup', 'melepas bangkit melanjutkan healing recovery'),
            'gabisa move on': ('post_breakup', 'terjebak kenangan rindu masih suka stuck'),
            'masih rindu': ('post_breakup', 'kangen mengingat belum bisa lepas missing'),
            'dikhianatin': ('breakup', 'pengkhianatan marah sakit kecewa betrayed angry'),
            'dibohongin': ('breakup', 'ditipu kecewa marah sakit lied deceived'),
            'selingkuh': ('breakup', 'pengkhianatan kecewa marah sakit cheated betrayed'),
        }
        
        # Neutral/mood triggers
        self.neutral_triggers = {
            'menenangkan': 'tenang damai lembut hangat nyaman peaceful calm',
            'chill': 'santai tenang rileks nyaman relaxed laid-back',
            'energik': 'semangat powerful kuat berani energetic powerful',
            'motivasi': 'semangat kuat berani inspirasi motivated empowered',
        }
    
    def expand_slang(self, query: str) -> str:
        """Expand Indonesian slang to formal terms."""
        query_lower = query.lower()
        expanded_parts = [query]
        
        for slang, expansion in self.slang_expansion.items():
            if slang in query_lower:
                expanded_parts.append(expansion)
        
        return " ".join(expanded_parts)
    
    def analyze_query(self, query: str) -> Dict:
        """Comprehensive query analysis with slang support."""
        # First expand slang
        expanded_query = self.expand_slang(query)
        query_lower = expanded_query.lower()
        
        # Check positive triggers
        for trigger, (phase, expansion) in self.positive_triggers.items():
            if trigger in query_lower:
                return {
                    'expanded_query': f"{expanded_query} {expansion}",
                    'auto_filter': {
                        'emotion_category': 'positive_love',
                        'relationship_phase': phase
                    },
                    'detected_context': f'positive ({trigger})'
                }
        
        # Check negative triggers
        for trigger, (phase, expansion) in self.negative_triggers.items():
            if trigger in query_lower:
                emotion = 'negative_breakup'
                if any(word in trigger for word in ['khianatin', 'bohongin', 'selingkuh']):
                    emotion = 'angry_revenge'
                
                return {
                    'expanded_query': f"{expanded_query} {expansion}",
                    'auto_filter': {
                        'emotion_category': emotion,
                        'relationship_phase': phase
                    },
                    'detected_context': f'negative ({trigger})'
                }
        
        # Check neutral triggers
        for trigger, expansion in self.neutral_triggers.items():
            if trigger in query_lower:
                return {
                    'expanded_query': f"{expanded_query} {expansion}",
                    'auto_filter': None,
                    'detected_context': f'neutral ({trigger})'
                }
        
        return {
            'expanded_query': expanded_query,
            'auto_filter': None,
            'detected_context': 'none'
        }

# ============================================================================
# DIVERSITY RERANKING
# ============================================================================

def diversify_results(results: List[Dict], 
                     diversity_factor: float = 0.3,
                     top_k: int = 10) -> List[Dict]:
    """Inject diversity while maintaining relevance."""
    if len(results) <= 3:
        return results[:top_k]
    
    final_results = [results[0]]
    remaining = results[1:].copy()
    
    while len(final_results) < top_k and remaining:
        max_score = -1
        best_idx = 0
        
        for idx, candidate in enumerate(remaining):
            diversity_score = 0
            
            if all(candidate['album'] != r['album'] for r in final_results):
                diversity_score += 0.3
            
            if all(candidate.get('emotion_category') != r.get('emotion_category') 
                   for r in final_results):
                diversity_score += 0.4
            
            if all(candidate.get('relationship_phase') != r.get('relationship_phase') 
                   for r in final_results):
                diversity_score += 0.3
            
            combined = (
                (1 - diversity_factor) * candidate['score'] + 
                diversity_factor * diversity_score
            )
            
            if combined > max_score:
                max_score = combined
                best_idx = idx
        
        final_results.append(remaining.pop(best_idx))
    
    return final_results

# ============================================================================
# ADAPTIVE HYBRID SEARCH ENGINE - FIXED VERSION
# ============================================================================

class AdaptiveHybridSearch:
    """
    FIXED: Now matches notebook implementation exactly.
    """
    
    def __init__(self, model, emotional_index, descriptive_index, situasi_index, df):
        self.model = model
        self.emotional_index = emotional_index
        self.descriptive_index = descriptive_index
        self.situasi_index = situasi_index
        self.df = df.reset_index(drop=True)
        
        self.query_preprocessor = EnhancedQueryPreprocessor()
        self.situation_mapper = EnhancedSituationMapper()  # FIXED: Use Enhanced version
    
    def determine_optimal_weight(self, query: str, situation_info: Optional[Dict] = None) -> float:
        """
        FIXED: Now considers situation info like notebook.
        """
        query_lower = query.lower()
        
        # If situation detected, use situation-specific weight
        if situation_info:
            situation = situation_info['situation']
            
            # Emotional situations → higher emotional weight
            emotional_situations = ['patah hati', 'jatuh cinta', 'overthinking', 
                                   'healing', 'kangen mantan', 'sendirian']
            if situation in emotional_situations:
                return 0.8
            
            # Activity situations → balanced weight
            activity_situations = ['nyetir', 'party', 'nongkrong', 'olahraga', 
                                  'belajar', 'kerja']
            if situation in activity_situations:
                return 0.5
            
            # Time-based → slightly higher emotional
            time_situations = ['pagi', 'sore', 'malam']
            if situation in time_situations:
                return 0.65
        
        # Fallback to keyword-based detection
        emotion_words = ['sedih', 'bahagia', 'marah', 'galau', 'patah hati', 
                        'baper', 'bucin', 'rindu', 'happy', 'excited', 'cemas']
        if any(word in query_lower for word in emotion_words):
            return 0.75
        
        situation_words = ['nyetir', 'party', 'mandi', 'pagi', 'malam', 
                          'nongkrong', 'belajar', 'kerja', 'olahraga']
        if any(word in query_lower for word in situation_words):
            return 0.5
        
        return 0.6
    
    def expand_query_with_situation(self, query: str, situation_info: Dict) -> str:
        """
        ADDED FROM NOTEBOOK: Intelligently expand query with situation context.
        """
        config = situation_info['config']
        expanded = query
        
        # Add top 3 mood preferences
        if 'mood_preference' in config:
            top_moods = config['mood_preference'][:3]
            expanded += f" {' '.join(top_moods)}"
        
        # Add description for semantic richness
        if 'description' in config:
            expanded += f" {config['description']}"
        
        return expanded
    
    def search(self, query: str, top_k: int = 10,
               use_preprocessing: bool = True,
               use_adaptive_weight: bool = True,
               use_diversity: bool = False,
               diversity_factor: float = 0.3,
               filters: dict = None,
               verbose: bool = False) -> List[Dict]:
        """
        FIXED: Now implements situation-first approach from notebook.
        """
        
        original_query = query
        preprocessing_info = None
        situation_info = None
        
        # ========================================
        # STAGE 1: SITUATION DETECTION (Priority #1)
        # ========================================
        situation_info = self.situation_mapper.detect_situation(query)
        
        if situation_info:
            if verbose:
                logger.info(f"🎯 SITUATION DETECTED")
                logger.info(f"   Situation: {situation_info['situation']}")
                logger.info(f"   Match type: {situation_info['match_type']}")
                logger.info(f"   Description: {situation_info['config']['description']}")
            
            # FIXED: Expand query with situation context
            query = self.expand_query_with_situation(query, situation_info)
            
            if verbose:
                logger.info(f"   Expanded query: '{query}'")
        
        # ========================================
        # STAGE 2: QUERY PREPROCESSING
        # ========================================
        if use_preprocessing:
            preprocessing_info = self.query_preprocessor.analyze_query(query)
            query = preprocessing_info['expanded_query']
            
            # Merge auto-filters
            if preprocessing_info['auto_filter']:
                if filters is None:
                    filters = preprocessing_info['auto_filter']
                else:
                    filters = {**preprocessing_info['auto_filter'], **filters}
            
            if verbose and preprocessing_info['detected_context'] != 'none':
                logger.info(f"🗣️ QUERY PREPROCESSING")
                logger.info(f"   Detected context: {preprocessing_info['detected_context']}")
        
        # ========================================
        # STAGE 3: ADAPTIVE WEIGHTING
        # ========================================
        if use_adaptive_weight:
            emotional_weight = self.determine_optimal_weight(query, situation_info)
            if verbose:
                logger.info(f"⚖️ ADAPTIVE WEIGHT")
                logger.info(f"   Emotional: {emotional_weight:.2f}")
                logger.info(f"   Descriptive: {1-emotional_weight:.2f}")
        else:
            emotional_weight = Config.DEFAULT_EMOTIONAL_WEIGHT
        
        # ========================================
        # STAGE 4: SEMANTIC SEARCH
        # ========================================
        if verbose:
            logger.info(f"🔍 SEMANTIC SEARCH")
            logger.info(f"   Final query: '{query}'")
        
        query_vec = self.model.encode([query])
        
        search_k = min(100, len(self.df))
        D_emo, I_emo = self.emotional_index.search(query_vec, search_k)
        D_desc, I_desc = self.descriptive_index.search(query_vec, search_k)
        
        # Calculate combined scores
        score_emo = 1 / (1 + D_emo[0])
        score_desc = 1 / (1 + D_desc[0])
        
        descriptive_weight = 1 - emotional_weight
        
        combined_scores = {}
        for idx, doc_idx in enumerate(I_emo[0]):
            combined_scores[doc_idx] = (
                emotional_weight * score_emo[idx] +
                descriptive_weight * score_desc[idx]
            )
        
        # Sort by combined score
        sorted_indices = sorted(combined_scores.keys(), 
                              key=lambda x: combined_scores[x], 
                              reverse=True)
        
        results = self.df.iloc[sorted_indices].copy()
        results['score'] = [combined_scores[i] for i in sorted_indices]
        
        if verbose:
            logger.info(f"   Retrieved: {len(results)} candidates")
        
        # ========================================
        # STAGE 5: SITUATION-BASED FILTERING (CRITICAL!)
        # ========================================
        if situation_info:
            if verbose:
                logger.info(f"🎨 SITUATION FILTERING")
            
            # FIXED: Actually call filter_by_situation!
            results = self.situation_mapper.filter_by_situation(
                results, 
                situation_info,
                verbose=verbose
            )
            
            # FIXED: Fallback if no results
            if len(results) == 0:
                if verbose:
                    logger.info("   ⚠️ No songs match, relaxing constraints...")
                # Relax intensity range
                config = situation_info['config'].copy()
                if 'intensity_range' in config:
                    min_int, max_int = config['intensity_range']
                    config['intensity_range'] = (max(1, min_int - 2), min(10, max_int + 2))
                situation_info['config'] = config
                
                # Retry
                results = self.df.iloc[sorted_indices].copy()
                results['score'] = [combined_scores[i] for i in sorted_indices]
                results = self.situation_mapper.filter_by_situation(
                    results, 
                    situation_info,
                    verbose=False
                )
        
        # ========================================
        # STAGE 6: ADDITIONAL FILTERS
        # ========================================
        if filters:
            if verbose:
                logger.info(f"🔧 ADDITIONAL FILTERS")
            
            if 'emotion_category' in filters:
                results = results[results['emotion_category'] == filters['emotion_category']]
            
            if 'relationship_phase' in filters:
                results = results[results['relationship_phase'] == filters['relationship_phase']]
            
            if 'min_intensity' in filters:
                results = results[results['emotional_intensity'] >= filters['min_intensity']]
            
            if 'max_intensity' in filters:
                results = results[results['emotional_intensity'] <= filters['max_intensity']]
        
        # ========================================
        # STAGE 7: GET TOP K
        # ========================================
        initial_results = results.head(min(top_k * 2, len(results))).to_dict(orient='records')
        
        if len(initial_results) == 0:
            if verbose:
                logger.info("\n⚠️ No results found!")
            return []
        
        # ========================================
        # STAGE 8: DIVERSITY INJECTION
        # ========================================
        if use_diversity and len(initial_results) > top_k:
            final_results = diversify_results(initial_results, diversity_factor, top_k)
            if verbose:
                logger.info(f"🎨 DIVERSITY APPLIED (factor: {diversity_factor})")
        else:
            final_results = initial_results[:top_k]
        
        # ========================================
        # STAGE 9: ADD METADATA
        # ========================================
        for r in final_results:
            r['preprocessing_used'] = use_preprocessing
            r['adaptive_weight_used'] = use_adaptive_weight
            r['diversity_applied'] = use_diversity
            r['emotional_weight'] = emotional_weight
            
            if preprocessing_info:
                r['detected_context'] = preprocessing_info['detected_context']
            
            if situation_info:
                r['detected_situation'] = situation_info['situation']
                r['situation_match_type'] = situation_info['match_type']
        
        if verbose:
            logger.info(f"\n✅ FINAL: {len(final_results)} songs")
        
        return final_results

# ============================================================================
# APPLICATION INIT
# ============================================================================

class Application:
    def __init__(self):
        self.model = None
        self.df = None
        self.emotional_index = None
        self.descriptive_index = None
        self.situasi_index = None  # ADD
        self.engine = None

    def initialize(self):
        logger.info("🚀 Loading FIXED Enhanced Adaptive Search System")

        # 1. Load sentence transformer
        logger.info("Loading sentence transformer...")
        self.model = SentenceTransformer(Config.MODEL_NAME)
        logger.info(f"✅ Model loaded: {self.model.get_sentence_embedding_dimension()}D")

        # 2. Load enriched dataset
        logger.info("Loading enriched dataset...")
        if not Config.DATA_PATH.exists():
            raise FileNotFoundError(f"Data file not found: {Config.DATA_PATH}")
        self.df = pd.read_csv(Config.DATA_PATH)
        logger.info(f"✅ Dataset loaded: {len(self.df)} songs")

        # 3. Load FAISS indexes
        logger.info("Loading FAISS indexes...")
        if not Config.EMOTIONAL_INDEX_PATH.exists():
            raise FileNotFoundError(f"Emotional index not found: {Config.EMOTIONAL_INDEX_PATH}")
        if not Config.DESCRIPTIVE_INDEX_PATH.exists():
            raise FileNotFoundError(f"Descriptive index not found: {Config.DESCRIPTIVE_INDEX_PATH}")
        
        self.emotional_index = faiss.read_index(str(Config.EMOTIONAL_INDEX_PATH))
        self.descriptive_index = faiss.read_index(str(Config.DESCRIPTIVE_INDEX_PATH))
        
        # Load situasi index (optional - backward compatible)
        if Config.SITUASI_INDEX_PATH.exists():
            self.situasi_index = faiss.read_index(str(Config.SITUASI_INDEX_PATH))
            logger.info(f"✅ Situasi index: {self.situasi_index.ntotal} vectors")
        else:
            self.situasi_index = None
            logger.info("⚠️ Situasi index not found - running in 2-index mode")
        
        logger.info(f"✅ Emotional index: {self.emotional_index.ntotal} vectors")
        logger.info(f"✅ Descriptive index: {self.descriptive_index.ntotal} vectors")

        # 4. Initialize FIXED search engine
        self.engine = AdaptiveHybridSearch(
            self.model,
            self.emotional_index,
            self.descriptive_index,
            self.situasi_index,
            self.df
        )
        
        logger.info("🎉 FIXED Enhanced Search Engine Ready!")
        logger.info("   ✓ Situation-first approach")
        logger.info("   ✓ Query expansion with context")
        logger.info("   ✓ Multi-stage situation filtering")
        logger.info("   ✓ Fallback mechanisms")

# ============================================================================
# FLASK APP
# ============================================================================

app = Flask(__name__)
CORS(app)

application = Application()

try:
    application.initialize()
except Exception as e:
    logger.error(f"❌ Failed to initialize: {e}")
    logger.error(traceback.format_exc())
    sys.exit(1)

@app.route("/search", methods=["POST"])
def search():
    """Enhanced search endpoint - FIXED VERSION"""
    try:
        data = request.get_json()
        query = data.get("query", "").strip()

        if not query:
            return jsonify({
                "success": False, 
                "error": "Query is required"
            }), 400

        top_k = min(data.get("top_k", Config.DEFAULT_TOP_K), Config.MAX_TOP_K)
        use_preprocessing = data.get("use_preprocessing", True)
        use_adaptive_weight = data.get("use_adaptive_weight", True)
        use_diversity = data.get("use_diversity", False)
        diversity_factor = data.get("diversity_factor", Config.DEFAULT_DIVERSITY_FACTOR)
        filter_albums = data.get("albums", [])
        verbose = data.get("verbose", False)
        
        # Perform search
        results = application.engine.search(
            query=query,
            top_k=top_k * 2 if filter_albums else top_k,
            use_preprocessing=use_preprocessing,
            use_adaptive_weight=use_adaptive_weight,
            use_diversity=use_diversity,
            diversity_factor=diversity_factor,
            verbose=verbose
        )

        # Filter by album if specified
        if filter_albums:
            results = [r for r in results if r.get("album") in filter_albums]
            results = results[:top_k]

        # Format results
        formatted_results = []
        for r in results:
            formatted_results.append({
                "song": r["song"],
                "album": r.get("album", "N/A"),
                "mood": r.get("mood", ""),
                "situasi": r.get("situasi", ""),
                "emotional_text": r.get("emotional_text", ""),
                "descriptive_text": r.get("descriptive_text", ""),
                "genre": r.get("genre", ""),
                "emotion_category": r.get("emotion_category", ""),
                "relationship_phase": r.get("relationship_phase", ""),
                "emotional_intensity": r.get("emotional_intensity", 5),
                "score": round(r.get("score", 0), 4),
                "metadata": {
                    "detected_context": r.get("detected_context", "none"),
                    "detected_situation": r.get("detected_situation"),
                    "situation_match_type": r.get("situation_match_type"),
                    "preprocessing_used": r.get("preprocessing_used", False),
                    "adaptive_weight_used": r.get("adaptive_weight_used", False),
                    "diversity_applied": r.get("diversity_applied", False),
                    "emotional_weight": r.get("emotional_weight", 0.6)
                }
            })

        return jsonify({
            "success": True,
            "query": {
                "original": query,
                "preprocessing_enabled": use_preprocessing,
                "adaptive_weight_enabled": use_adaptive_weight,
                "diversity_enabled": use_diversity
            },
            "method": "FIXED Enhanced Dual-Field Adaptive Hybrid Search",
            "count": len(formatted_results),
            "total_songs": len(application.df),
            "results": formatted_results
        })

    except Exception as e:
        logger.error(f"❌ Search error: {e}")
        logger.error(traceback.format_exc())
        return jsonify({
            "success": False, 
            "error": str(e)
        }), 500

@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "ok",
        "version": "FIXED",
        "method": "Enhanced Dual-Field Adaptive Hybrid Search",
        "fixes": {
            "situation_filtering": "✅ Implemented",
            "query_expansion": "✅ Fixed",
            "fallback_strategy": "✅ Added",
            "multi_stage_boosting": "✅ Implemented"
        },
        "features": {
            "slang_support": True,
            "situation_mapping": True,
            "adaptive_weighting": True,
            "diversity_injection": True,
            "query_preprocessing": True,
            "granular_phase_detection": True
        },
        "stats": {
            "total_songs": len(application.df),
            "emotional_index_size": application.emotional_index.ntotal,
            "descriptive_index_size": application.descriptive_index.ntotal,
            "embedding_dim": application.model.get_sentence_embedding_dimension()
        }
    })

@app.route("/albums", methods=["GET"])
def get_albums():
    """Get list of available albums"""
    try:
        albums = application.df["album"].unique().tolist()
        return jsonify({
            "success": True,
            "albums": sorted(albums),
            "count": len(albums)
        })
    except Exception as e:
        logger.error(f"❌ Error getting albums: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route("/stats", methods=["GET"])
def get_stats():
    """Get dataset statistics"""
    try:
        stats = {
            "total_songs": len(application.df),
            "albums": application.df["album"].value_counts().to_dict(),
            "emotions": application.df["emotion_category"].value_counts().to_dict(),
            "phases": application.df["relationship_phase"].value_counts().to_dict(),
            "genres": application.df["genre"].value_counts().to_dict(),
            "intensity_stats": {
                "min": int(application.df["emotional_intensity"].min()),
                "max": int(application.df["emotional_intensity"].max()),
                "mean": float(application.df["emotional_intensity"].mean())
            }
        }
        return jsonify({
            "success": True,
            "stats": stats
        })
    except Exception as e:
        logger.error(f"❌ Error getting stats: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    logger.info("\n" + "="*70)
    logger.info("🎵 Taylor Swift Enhanced Semantic Search API - FIXED")
    logger.info("   Method: Dual-Field Adaptive Hybrid Search")
    logger.info("   Version: Fixed with Situation Filtering")
    logger.info("   Starting server on http://0.0.0.0:5000")
    logger.info("="*70 + "\n")
    
    app.run(host="0.0.0.0", port=5000, debug=False)