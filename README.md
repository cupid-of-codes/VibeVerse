# VibeVerse AI 🌌
> **"Your Taste Has a Universe."**  
> Futuristic, Bilingual, Adaptive Music & Entertainment Intelligence Platform.

---

## 🌟 Overview

VibeVerse connects music preferences with movie and web-series preferences. It analyses entertainment choices across both domains, understands emotional and thematic similarities, and dynamically generates cross-domain recommendations with equal parity for **English** and **Hindi** content.

### Core Cross-Domain Intelligence Directions:
1. **Music ➔ Movies**: Recommends cinematic films sharing the mood, aesthetic, and themes of your favorite tracks.
2. **Music ➔ Web Series**: Maps musical vibe to immersive serialized television.
3. **Cinema ➔ Music (Reverse Discovery)**: Discovers resonant soundtracks and songs from your cinema taste.
4. **Mood Lab (Mood-to-Story Matching)**: Synthesizes story archetypes and matched films from emotional frequencies.
5. **Unified Entertainment Personality**: Fuses music and cinema into a dynamic taste profile.

---

## 🏗️ Architectural Fix: Monotonic Preference Synchronization

Previous versions of entertainment recommendation engines suffered from stale AI states where preference changes failed to propagate. VibeVerse V2 solves this through a rigorous 3-tier architecture:

1. **Single Source of Truth (`backend/services/preference_service.py`)**: All user actions (Add, Remove, Like, Dislike, Rate, Language, Mood) flow through one authoritative service.
2. **Monotonic Versioning (`preference_version: int`)**: Every user action increments an integer counter. Every profile, recommendation, and cache entry is stamped with this version.
3. **Dependency-Aware Cache Invalidation (`backend/services/cache_service.py`)**: Instant invalidation of dependent recommendation caches when the version changes.
4. **Reactive Frontend State Guard (`frontend/js/state.js`)**: Out-of-order or slow asynchronous responses where `response.version < state.version` are automatically rejected.

---

## 🚀 Getting Started

### 1. Requirements
- Python 3.10+
- Modern Web Browser (Chrome, Edge, Firefox, Safari)

### 2. Installation
```bash
pip install -r requirements.txt
```

### 3. Running the Application
Launch the FastAPI server:
```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

Open your browser at:
```
http://127.0.0.1:8000
```

---

## 🧪 Automated Regression Test Suite

VibeVerse includes an automated suite verifying all 12 core preference synchronization scenarios:

```bash
python -m pytest tests/test_preference_synchronization.py -v
```

All 12 scenarios run in under 10 seconds:
- ✅ Add English song updates profile & recommendations
- ✅ Remove Hindi song updates mood & genre distributions
- ✅ Change song rating updates weights
- ✅ Add movie updates reverse music recommendations
- ✅ Remove web series updates distribution
- ✅ Hindi filter returns 100% Hindi recommendations
- ✅ All Languages filter provides balanced representation
- ✅ Rapid successive updates preserve monotonic consistency
- ✅ Browser sessions persist via SQLite
- ✅ Graceful validation error handling
- ✅ Add and remove same item accurate subtraction
- ✅ Version guard rejects stale asynchronous responses

---

## 🎨 Visual Identity & Futuristic UI Elements
- **Cosmic Void Foundation**: `#090A12` with atmospheric cyan, violet, and magenta glows.
- **The Vibe Orb**: An interactive HTML5 Canvas visualizer whose rotation, wave frequency, and color palette are driven directly by calculated audio energy, valence, and diversity metrics.
- **Cinematic Recommendation Cards**: Glowing resonance badges, expandable Explainable AI rationales, and star rating controls.
- **Mood Lab**: 10 interactive holographic portals to synthesize stories from emotional resonance.
- **Analytics Visualizer**: Real-time Chart.js polar radar, genre distributions, and bilingual analytics.
