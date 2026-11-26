"""
Clustering and Personality Analysis for VibeVerse AI.
Derives dynamic Primary and Secondary Music and Entertainment personalities,
acoustic averages for Vibe Orb animation, and taste diversity metrics.
"""

from typing import List, Dict, Any
from collections import Counter
import numpy as np


class PersonalityAnalyzer:
    @staticmethod
    def analyze_music_profile(favorite_songs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Compute comprehensive, dynamic music personality from favorite songs."""
        if not favorite_songs:
            return {
                "primary_personality": "Cosmic Voyager",
                "secondary_personality": "Uncharted Melody",
                "tagline": "Your universe is waiting to be tuned.",
                "archetype_description": "Add songs to awaken your personalized acoustic profile.",
                "energy": 0.5,
                "valence": 0.5,
                "tempo": 100.0,
                "diversity_score": 0.2,
                "top_genres": [],
                "top_artists": [],
                "mood_distribution": {},
                "language_distribution": {"English": 50, "Hindi": 50}
            }

        # Calculate audio feature aggregates
        energies = []
        valences = []
        tempos = []
        genres = []
        artists = []
        moods = []
        languages = []

        for s in favorite_songs:
            af = s.get("audio_features", {})
            energies.append(af.get("energy", 0.5))
            valences.append(af.get("valence", 0.5))
            tempos.append(af.get("tempo", 100))
            genres.extend(s.get("genres", []))
            moods.extend(s.get("mood_tags", []))
            if s.get("artist"):
                artists.append(s["artist"])
            if s.get("language"):
                languages.append(s["language"])

        avg_energy = float(np.mean(energies)) if energies else 0.5
        avg_valence = float(np.mean(valences)) if valences else 0.5
        avg_tempo = float(np.mean(tempos)) if tempos else 100.0

        # Frequency distributions
        genre_counts = Counter(genres)
        artist_counts = Counter(artists)
        mood_counts = Counter(moods)
        lang_counts = Counter(languages)

        top_genres = [g for g, _ in genre_counts.most_common(5)]
        top_artists = [a for a, _ in artist_counts.most_common(5)]

        # Calculate diversity score (genre entropy normalized)
        num_genres = len(genre_counts)
        diversity_score = min(1.0, round(num_genres / 8.0, 2))

        # Determine Primary & Secondary Personalities based on audio & mood features
        primary, secondary, tagline, desc = PersonalityAnalyzer._derive_music_archetype(
            avg_energy, avg_valence, top_genres, mood_counts
        )

        total_langs = sum(lang_counts.values()) or 1
        lang_dist = {
            lang: round((count / total_langs) * 100)
            for lang, count in lang_counts.items()
        }

        return {
            "primary_personality": primary,
            "secondary_personality": secondary,
            "tagline": tagline,
            "archetype_description": desc,
            "energy": round(avg_energy, 2),
            "valence": round(avg_valence, 2),
            "tempo": round(avg_tempo, 1),
            "diversity_score": diversity_score,
            "top_genres": top_genres,
            "top_artists": top_artists,
            "mood_distribution": dict(mood_counts),
            "language_distribution": lang_dist
        }

    @staticmethod
    def _derive_music_archetype(energy: float, valence: float, genres: List[str], moods: Counter):
        genres_lower = [g.lower() for g in genres]
        top_moods = [m for m, _ in moods.most_common(2)]

        if any("sufi" in g or "ghazal" in g for g in genres_lower):
            return (
                "Soulful Sufi Mystic",
                "Acoustic Philosopher",
                "Drawn to transcendental poetry, spiritual longing, and meditative peace.",
                "Your selections reflect a deep connection to acoustic traditions and heartfelt introspective lyricism."
            )
        elif any("synth" in g or "electronic" in g for g in genres_lower) and energy > 0.6:
            return (
                "Neon Cyber Voyager",
                "Retro-Futuristic Dreamer",
                "Pulsing with synth arpeggios, late-night driving beats, and cinematic neon.",
                "You thrive in atmospheric electronic soundscapes drenched in nocturnal energy."
            )
        elif energy > 0.75 and valence > 0.5:
            return (
                "High-Octane Defiant",
                "Street Anthem Pioneer",
                "Fuelled by relentless adrenaline, powerful rhythms, and fierce determination.",
                "Your sound is vibrant, defiant, and loaded with infectious momentum."
            )
        elif valence < 0.4 and energy < 0.5:
            return (
                "Nocturnal Melancholist",
                "Introspective Solitary",
                "Subtle piano chords, rainy reflections, and haunting emotional beauty.",
                "You find comfort in vulnerability, slow tempos, and poetic sorrow."
            )
        elif "Dreamy" in top_moods or "Peaceful" in top_moods:
            return (
                "Ethereal Dream Weaver",
                "Ambient Drifter",
                "Floating textures, gentle acoustics, and expansive cloud-like harmonies.",
                "You prefer serene, spacious compositions that evoke weightlessness."
            )
        else:
            return (
                "Eclectic Storyteller",
                "Melodic Harmonist",
                "A balanced universe of heartfelt melodies, timeless hooks, and shifting moods.",
                "Your taste seamlessly traverses diverse genres and narrative emotional journeys."
            )

    @staticmethod
    def analyze_entertainment_profile(
        favorite_items: List[Dict[str, Any]],
        music_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Compute unified cross-domain entertainment personality."""
        if not favorite_items:
            return {
                "entertainment_personality": "Cosmic Cinematic Explorer",
                "narrative_affinity": "Multi-dimensional storytelling",
                "cross_domain_theme": "Harmonizing sonic moods with cinematic horizons",
                "cinema_genres": [],
                "unified_moods": music_profile.get("mood_distribution", {})
            }

        genres = []
        themes = []
        moods = []

        for item in favorite_items:
            genres.extend(item.get("genres", []))
            themes.extend(item.get("themes", []))
            moods.extend(item.get("mood_profile", []))

        genre_counts = Counter(genres)
        theme_counts = Counter(themes)
        mood_counts = Counter(moods)

        top_genres = [g for g, _ in genre_counts.most_common(5)]
        top_themes = [t for t, _ in theme_counts.most_common(5)]

        # Determine entertainment archetype
        genres_lower = [g.lower() for g in top_genres]
        if any("sci-fi" in g or "cyberpunk" in g for g in genres_lower):
            personality = "Cybernetic Horizon Voyager"
            narrative = "High-concept speculative fiction, neon existentialism, and artificial consciousness."
        elif any("neo-noir" in g or "crime" in g for g in genres_lower):
            personality = "Cinematic Noir Philosopher"
            narrative = "Atmospheric grit, complex anti-heroes, moral ambiguity, and nocturnal tension."
        elif any("romance" in g or "slice of life" in g for g in genres_lower):
            personality = "Heartfelt Humanist"
            narrative = "Tender interpersonal relationships, unspoken desires, and bittersweet realism."
        elif any("folk horror" in g or "dark fantasy" in g for g in genres_lower):
            personality = "Mythic Gothic Seeker"
            narrative = "Ancestral curses, rain-drenched lore, and profound psychological mystery."
        else:
            personality = "Dynamic Narrative Polymath"
            narrative = "Rich genre-blending epics, character-driven transformations, and evocative atmosphere."

        return {
            "entertainment_personality": personality,
            "narrative_affinity": narrative,
            "cross_domain_theme": f"Intersects {', '.join(top_genres[:3])} with {music_profile.get('primary_personality', 'Music')}",
            "cinema_genres": top_genres,
            "top_themes": top_themes,
            "unified_moods": dict(mood_counts)
        }
