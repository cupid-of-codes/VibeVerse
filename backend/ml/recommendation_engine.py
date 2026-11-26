"""
Cross-Domain Recommendation Engine for VibeVerse AI.
Connects music preferences with movies and web-series preferences using
vectorized Cosine Similarity, Multilingual TF-IDF, Weighted Multi-Feature Scoring,
and Explainable AI attribution.
"""

from typing import List, Dict, Any, Optional
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from backend.ml.multilingual_processing import normalize_multilingual_text


class CrossDomainRecommendationEngine:
    def __init__(self, w_genre: float = 0.35, w_mood: float = 0.30, w_theme: float = 0.25, w_rating: float = 0.10):
        # Configurable weights
        total = w_genre + w_mood + w_theme + w_rating
        self.w_genre = w_genre / total
        self.w_mood = w_mood / total
        self.w_theme = w_theme / total
        self.w_rating = w_rating / total

        # Shared bilingual TF-IDF vectorizer
        self.tfidf = TfidfVectorizer(
            preprocessor=normalize_multilingual_text,
            token_pattern=r"(?u)\b\w+\b",
            ngram_range=(1, 2),
            min_df=1
        )

    def _calculate_jaccard(self, list_a: List[str], list_b: List[str]) -> float:
        """Compute Jaccard similarity between two lists of tokens/tags."""
        set_a = set(x.lower().strip() for x in list_a if x)
        set_b = set(x.lower().strip() for x in list_b if x)
        if not set_a or not set_b:
            return 0.0
        intersection = len(set_a & set_b)
        union = len(set_a | set_b)
        return float(intersection / union) if union > 0 else 0.0

    def _build_text_corpus(self, items: List[Any], item_type: str) -> List[str]:
        """Combine title, genres, themes, and descriptions into a rich text corpus."""
        corpus = []
        for it in items:
            if item_type == "song":
                genres = " ".join(it.genres)
                moods = " ".join(it.mood_tags)
                themes = " ".join(it.themes)
                text = f"{it.title} {it.original_title or ''} {it.artist} {genres} {moods} {themes} {it.description or ''}"
            else:
                genres = " ".join(it.genres)
                moods = " ".join(it.mood_profile)
                themes = " ".join(it.themes)
                text = f"{it.title} {it.original_title or ''} {genres} {moods} {themes} {it.description or ''}"
            corpus.append(text)
        return corpus

    def rank_candidates(
        self,
        source_items: List[Dict[str, Any]],
        candidate_items: List[Any],
        target_item_type: str,
        language_filter: str = "All Languages",
        top_k: int = 12
    ) -> List[Dict[str, Any]]:
        """
        Rank candidate entertainment or music items based on multi-feature weighted similarity
        against user's source items (with interaction and rating weights).
        """
        if not candidate_items:
            return []

        # 1. Apply language filter
        filtered_candidates = []
        for cand in candidate_items:
            if language_filter == "All Languages":
                filtered_candidates.append(cand)
            elif language_filter.lower() == cand.language.lower():
                filtered_candidates.append(cand)

        if not filtered_candidates:
            # Fallback to candidates if filter resulted in empty list
            filtered_candidates = candidate_items

        # If user has no source preferences, provide curated highlights
        if not source_items:
            return self._build_cold_start_recommendations(filtered_candidates, target_item_type, language_filter, top_k)

        # 2. Extract weighted source profile
        source_genres = []
        source_moods = []
        source_themes = []
        source_texts = []
        source_weights = []
        source_titles = []

        for src in source_items:
            interaction = src.get("interaction", "favorite")
            rating = src.get("rating")
            
            # Interaction weight
            weight = 1.0
            if interaction == "disliked":
                continue  # Disliked items do not contribute to positive similarity
            elif interaction == "liked":
                weight = 1.2
            elif interaction == "favorite":
                weight = 1.5

            if rating is not None:
                # 1.0 to 5.0 scale normalized to 0.5 - 2.0
                weight *= (rating / 2.5)

            source_weights.append(weight)
            source_titles.append(src.get("title", ""))
            source_genres.extend(src.get("genres", []))
            source_moods.extend(src.get("mood_tags", []) if "mood_tags" in src else src.get("mood_profile", []))
            source_themes.extend(src.get("themes", []))

            desc = src.get("description", "")
            title = src.get("title", "")
            orig = src.get("original_title", "")
            combined_text = f"{title} {orig} {' '.join(source_genres)} {' '.join(source_moods)} {' '.join(source_themes)} {desc}"
            source_texts.append(combined_text)

        if not source_texts:
            return self._build_cold_start_recommendations(filtered_candidates, target_item_type, language_filter, top_k)

        # 3. TF-IDF Thematic Similarity
        candidate_corpus = self._build_text_corpus(filtered_candidates, target_item_type)
        all_corpus = source_texts + candidate_corpus

        try:
            tfidf_matrix = self.tfidf.fit_transform(all_corpus)
            num_src = len(source_texts)
            src_vectors = tfidf_matrix[:num_src]
            cand_vectors = tfidf_matrix[num_src:]

            # Weighted average source vector
            weights_arr = np.array(source_weights).reshape(-1, 1)
            weights_sum = np.sum(weights_arr) or 1.0
            composite_src_vec = np.sum(src_vectors.toarray() * weights_arr, axis=0) / weights_sum
            composite_src_vec = composite_src_vec.reshape(1, -1)

            theme_sims = cosine_similarity(composite_src_vec, cand_vectors)[0]
        except Exception:
            theme_sims = np.zeros(len(filtered_candidates))

        # 4. Multi-Feature Scoring & Explanation Generation
        scored_results = []
        for idx, cand in enumerate(filtered_candidates):
            cand_genres = cand.genres
            cand_moods = cand.mood_tags if target_item_type == "song" else cand.mood_profile
            cand_themes = cand.themes

            genre_sim = self._calculate_jaccard(source_genres, cand_genres)
            mood_sim = self._calculate_jaccard(source_moods, cand_moods)
            theme_sim = float(theme_sims[idx]) if idx < len(theme_sims) else 0.0
            
            # Baseline item quality/rating boost
            item_rating = getattr(cand, "rating", None)
            rating_boost = (item_rating / 10.0) if item_rating else 0.75

            # Composite weighted score
            final_score = (
                self.w_genre * genre_sim +
                self.w_mood * mood_sim +
                self.w_theme * theme_sim +
                self.w_rating * rating_boost
            )

            # Find specific overlap for Explainable AI
            shared_genres = list(set(g.title() for g in source_genres) & set(g.title() for g in cand_genres))
            matched_moods = list(set(m.title() for m in source_moods) & set(m.title() for m in cand_moods))
            thematic_res = list(set(t.lower() for t in source_themes) & set(t.lower() for t in cand_themes))

            # Contributing favorite titles
            top_contributing = [t for t in source_titles if t][:2]

            # Construct natural language explanation
            explanation_parts = []
            if shared_genres:
                explanation_parts.append(f"shares {', '.join(shared_genres[:2])} aesthetic")
            if matched_moods:
                explanation_parts.append(f"mirrors the {', '.join(matched_moods[:2])} emotional tone")
            if thematic_res:
                explanation_parts.append(f"explores related themes ({', '.join(thematic_res[:2])})")
            
            if top_contributing and explanation_parts:
                summary_text = f"Connected to your affinity for '{top_contributing[0]}' because it {' and '.join(explanation_parts)}."
            elif explanation_parts:
                summary_text = f"Recommended because it {' and '.join(explanation_parts)}."
            else:
                summary_text = f"Strong resonance with your current {cand.language} entertainment mood and genre preferences."

            explanation = {
                "shared_genres": shared_genres[:4],
                "matching_moods": matched_moods[:4],
                "thematic_resonance": thematic_res[:4],
                "language_match": True,
                "contributing_favorites": top_contributing,
                "summary_text": summary_text
            }

            director_or_artist = getattr(cand, "artist", None) or getattr(cand, "director", None) or ""

            scored_results.append({
                "id": cand.id,
                "title": cand.title,
                "original_title": cand.original_title,
                "item_type": target_item_type,
                "language": cand.language,
                "year": cand.year,
                "director_or_artist": director_or_artist,
                "match_score": round(float(final_score * 100), 1),
                "genres": cand_genres,
                "moods": cand_moods,
                "themes": cand_themes,
                "description": cand.description,
                "explanation": explanation
            })

        # Sort by match score descending
        scored_results.sort(key=lambda x: x["match_score"], reverse=True)

        # Ensure balanced bilingual representation when "All Languages" is selected
        if language_filter == "All Languages":
            return self._balance_bilingual_results(scored_results, top_k)
        else:
            return scored_results[:top_k]

    def _balance_bilingual_results(self, items: List[Dict[str, Any]], top_k: int) -> List[Dict[str, Any]]:
        """Ensure meaningful representation of both English and Hindi results."""
        english_items = [it for it in items if it["language"] == "English"]
        hindi_items = [it for it in items if it["language"] == "Hindi"]

        if not english_items or not hindi_items:
            return items[:top_k]

        balanced = []
        i, j = 0, 0
        while len(balanced) < top_k and (i < len(english_items) or j < len(hindi_items)):
            if i < len(english_items):
                balanced.append(english_items[i])
                i += 1
            if len(balanced) < top_k and j < len(hindi_items):
                balanced.append(hindi_items[j])
                j += 1

        return balanced

    def _build_cold_start_recommendations(
        self,
        candidates: List[Any],
        target_item_type: str,
        language_filter: str,
        top_k: int
    ) -> List[Dict[str, Any]]:
        """Return curated universe discovery items for onboarding users."""
        results = []
        for cand in candidates:
            cand_genres = cand.genres
            cand_moods = cand.mood_tags if target_item_type == "song" else cand.mood_profile
            cand_themes = cand.themes
            director_or_artist = getattr(cand, "artist", None) or getattr(cand, "director", None) or ""

            results.append({
                "id": cand.id,
                "title": cand.title,
                "original_title": cand.original_title,
                "item_type": target_item_type,
                "language": cand.language,
                "year": cand.year,
                "director_or_artist": director_or_artist,
                "match_score": 88.0,
                "genres": cand_genres,
                "moods": cand_moods,
                "themes": cand_themes,
                "description": cand.description,
                "explanation": {
                    "shared_genres": cand_genres[:2],
                    "matching_moods": cand_moods[:2],
                    "thematic_resonance": cand_themes[:2],
                    "language_match": True,
                    "contributing_favorites": [],
                    "summary_text": f"Universal VibeVerse highlight in {cand.language} entertainment."
                }
            })

        if language_filter == "All Languages":
            return self._balance_bilingual_results(results, top_k)
        return results[:top_k]
