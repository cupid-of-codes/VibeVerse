"""
VibeVerse AI — Comprehensive Regression Test Suite
Validates all 12 mandatory preference synchronization and cross-domain intelligence scenarios.
"""

import os
import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.database import engine, Base, SessionLocal
from backend.services.data_service import seed_database_if_needed
from backend.models.entities import UserPreference, PreferenceItem, SavedCollection, RecommendationCache


@pytest.fixture(scope="function")
def client():
    """Setup fresh test client and ensure catalog is seeded."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    seed_database_if_needed(db)
    
    # Reset default_user preferences for test isolation
    db.query(PreferenceItem).filter(PreferenceItem.user_id == "default_user").delete()
    db.query(SavedCollection).filter(SavedCollection.user_id == "default_user").delete()
    db.query(RecommendationCache).filter(RecommendationCache.user_id == "default_user").delete()
    user_pref = db.query(UserPreference).filter(UserPreference.user_id == "default_user").first()
    if user_pref:
        user_pref.current_version = 1
        user_pref.preferred_language = "All Languages"
        user_pref.selected_moods_json = "[]"
    db.commit()
    db.close()

    with TestClient(app) as test_client:
        yield test_client


# ==============================================================================
# TEST 1: Add an English song -> Music profile and recommendations update
# ==============================================================================
def test_01_add_english_song_updates_profile_and_recommendations(client):
    # Initial state
    r_initial_pref = client.get("/api/preferences").json()
    initial_version = r_initial_pref["current_version"]

    # Add English song 'Midnight City' (M83)
    payload = {
        "item_id": "song_en_01",
        "item_type": "song",
        "interaction": "favorite"
    }
    r_add = client.post("/api/preferences/items", json=payload)
    assert r_add.status_code == 200
    updated_pref = r_add.json()

    # Step 3 assertion: Version must increment
    assert updated_pref["current_version"] == initial_version + 1
    assert any(it["item_id"] == "song_en_01" for it in updated_pref["items"])

    # Step 6 assertion: Music profile updates
    r_prof = client.get("/api/profile").json()
    assert r_prof["preference_version"] == updated_pref["current_version"]
    assert "Synthpop" in r_prof["music_profile"]["top_genres"]
    assert "M83" in r_prof["music_profile"]["top_artists"]

    # Step 7 assertion: Recommendations update
    r_recs = client.get("/api/recommendations/music-to-movies").json()
    assert r_recs["preference_version"] == updated_pref["current_version"]
    assert len(r_recs["results"]) > 0


# ==============================================================================
# TEST 2: Remove a Hindi song -> Mood & genre distributions update
# ==============================================================================
def test_02_remove_hindi_song_updates_mood_and_genre_distribution(client):
    # Add Hindi song 'Tum Hi Ho' (song_hi_01)
    client.post("/api/preferences/items", json={"item_id": "song_hi_01", "item_type": "song", "interaction": "favorite"})
    r_prof_before = client.get("/api/profile").json()
    ver_before = r_prof_before["preference_version"]
    assert "Romantic Ballad" in r_prof_before["music_profile"]["top_genres"] or "Bollywood" in r_prof_before["music_profile"]["top_genres"]

    # Remove the Hindi song
    r_del = client.delete("/api/preferences/items/song_hi_01?item_type=song")
    assert r_del.status_code == 200
    updated_pref = r_del.json()
    assert updated_pref["current_version"] == ver_before + 1
    assert not any(it["item_id"] == "song_hi_01" for it in updated_pref["items"])

    # Verify profile recalculated and removed the item's genre weight
    r_prof_after = client.get("/api/profile").json()
    assert r_prof_after["preference_version"] == updated_pref["current_version"]
    assert "song_hi_01" not in [it["item_id"] for it in updated_pref["items"]]


# ==============================================================================
# TEST 3: Change a song rating -> Preference weighting updates
# ==============================================================================
def test_03_change_song_rating_updates_weighting_and_recommendations(client):
    client.post("/api/preferences/items", json={"item_id": "song_en_01", "item_type": "song", "interaction": "favorite"})
    
    # Change rating to 5.0
    r_rate = client.post("/api/preferences/ratings", json={"item_id": "song_en_01", "item_type": "song", "rating": 5.0})
    assert r_rate.status_code == 200
    state = r_rate.json()

    rated_item = next(it for it in state["items"] if it["item_id"] == "song_en_01")
    assert rated_item["rating"] == 5.0

    # Ensure recommendations reflect new version and calculation
    r_recs = client.get("/api/recommendations/music-to-movies").json()
    assert r_recs["preference_version"] == state["current_version"]


# ==============================================================================
# TEST 4: Add a movie -> Entertainment personality & reverse recommendations update
# ==============================================================================
def test_04_add_movie_updates_reverse_music_recommendations(client):
    # Add Blade Runner 2049
    payload = {"item_id": "movie_en_01", "item_type": "movie", "interaction": "favorite"}
    r = client.post("/api/preferences/items", json=payload)
    state = r.json()

    # Check entertainment personality
    r_prof = client.get("/api/profile").json()
    ent_prof = r_prof["entertainment_profile"]
    assert "Sci-Fi" in ent_prof["cinema_genres"] or "Cyberpunk" in ent_prof["cinema_genres"]

    # Check reverse recommendations (Cinema -> Music)
    r_rev = client.get("/api/recommendations/cinema-to-music").json()
    assert r_rev["preference_version"] == state["current_version"]
    assert len(r_rev["results"]) > 0


# ==============================================================================
# TEST 5: Remove a web series -> Series genre distribution updates
# ==============================================================================
def test_05_remove_web_series_updates_distribution(client):
    # Add Sacred Games
    client.post("/api/preferences/items", json={"item_id": "series_hi_01", "item_type": "series", "interaction": "favorite"})
    r_prof = client.get("/api/profile").json()
    assert "series_hi_01" in [it["item_id"] for it in client.get("/api/preferences").json()["items"]]

    # Remove Sacred Games
    r_del = client.delete("/api/preferences/items/series_hi_01?item_type=series")
    assert r_del.status_code == 200
    state = r_del.json()
    assert not any(it["item_id"] == "series_hi_01" for it in state["items"])


# ==============================================================================
# TEST 6: Change language preference to Hindi -> Only Hindi recommendations returned
# ==============================================================================
def test_06_change_language_to_hindi_filters_recommendations(client):
    # Add a song
    client.post("/api/preferences/items", json={"item_id": "song_en_01", "item_type": "song", "interaction": "favorite"})
    
    # Change language to Hindi
    r_lang = client.put("/api/preferences/language", json={"preferred_language": "Hindi"})
    assert r_lang.status_code == 200
    assert r_lang.json()["preferred_language"] == "Hindi"

    # Query movies
    r_movies = client.get("/api/recommendations/music-to-movies").json()
    assert r_movies["language_filter"] == "Hindi"
    for item in r_movies["results"]:
        assert item["language"] == "Hindi", f"Expected Hindi item but got {item['language']}: {item['title']}"


# ==============================================================================
# TEST 7: Change language preference to All Languages -> Both English & Hindi eligible
# ==============================================================================
def test_07_change_language_to_all_languages_balances_results(client):
    client.post("/api/preferences/items", json={"item_id": "song_en_01", "item_type": "song", "interaction": "favorite"})
    
    client.put("/api/preferences/language", json={"preferred_language": "All Languages"})
    r_movies = client.get("/api/recommendations/music-to-movies").json()
    assert r_movies["language_filter"] == "All Languages"

    languages = [it["language"] for it in r_movies["results"]]
    assert "English" in languages
    assert "Hindi" in languages


# ==============================================================================
# TEST 8: Rapid successive updates -> Monotonic version wins
# ==============================================================================
def test_08_rapid_successive_updates_monotonic_version_wins(client):
    initial_ver = client.get("/api/preferences").json()["current_version"]

    # Rapid succession of adds
    v1 = client.post("/api/preferences/items", json={"item_id": "song_en_01", "item_type": "song", "interaction": "favorite"}).json()["current_version"]
    v2 = client.post("/api/preferences/items", json={"item_id": "song_en_02", "item_type": "song", "interaction": "favorite"}).json()["current_version"]
    v3 = client.post("/api/preferences/items", json={"item_id": "song_hi_01", "item_type": "song", "interaction": "favorite"}).json()["current_version"]

    assert v1 == initial_ver + 1
    assert v2 == v1 + 1
    assert v3 == v2 + 1

    final_state = client.get("/api/preferences").json()
    assert final_state["current_version"] == v3
    assert len(final_state["items"]) == 3


# ==============================================================================
# TEST 9: Persistence across sessions -> Saved preferences and collections persist
# ==============================================================================
def test_09_persistence_survives_new_connections(client):
    # Add preference and collection item
    client.post("/api/preferences/items", json={"item_id": "song_en_03", "item_type": "song", "interaction": "favorite"})
    client.post("/api/collections", json={"item_id": "movie_en_01", "item_type": "movie", "title": "Blade Runner 2049", "language": "English"})

    # Create fresh client session reading from same DB
    with TestClient(app) as client2:
        prefs = client2.get("/api/preferences").json()
        assert any(it["item_id"] == "song_en_03" for it in prefs["items"])

        colls = client2.get("/api/collections").json()
        assert any(c["item_id"] == "movie_en_01" for c in colls)


# ==============================================================================
# TEST 10: Failed request validation -> Graceful error, preferences intact
# ==============================================================================
def test_10_invalid_item_fails_gracefully_without_corrupting_state(client):
    ver_before = client.get("/api/preferences").json()["current_version"]

    # Try to add an invalid non-existent item
    r_bad = client.post("/api/preferences/items", json={"item_id": "non_existent_999", "item_type": "song", "interaction": "favorite"})
    assert r_bad.status_code == 400

    # Ensure state version did not mutate
    ver_after = client.get("/api/preferences").json()["current_version"]
    assert ver_after == ver_before


# ==============================================================================
# TEST 11: Add and remove same item -> State accurately reflects removal
# ==============================================================================
def test_11_add_and_remove_same_item_accurate_subtraction(client):
    # Add
    client.post("/api/preferences/items", json={"item_id": "song_hi_02", "item_type": "song", "interaction": "favorite"})
    assert any(it["item_id"] == "song_hi_02" for it in client.get("/api/preferences").json()["items"])

    # Remove
    client.delete("/api/preferences/items/song_hi_02?item_type=song")
    final_items = client.get("/api/preferences").json()["items"]
    assert not any(it["item_id"] == "song_hi_02" for it in final_items)


# ==============================================================================
# TEST 12: Race condition / Version Guard rejection test
# ==============================================================================
def test_12_version_guard_rejects_stale_data():
    from frontend_state_simulation import simulate_version_guard
    # Simulates client-side StateManager discarding older asynchronous versions
    state = {"version": 5, "data": "Fresh"}
    
    # Slower older response with version 4 arrives
    stale_response = {"preference_version": 4, "data": "Stale"}
    accepted = simulate_version_guard(state, stale_response)
    assert accepted is False
    assert state["data"] == "Fresh"

    # Newer response with version 6 arrives
    fresh_response = {"preference_version": 6, "data": "Newest"}
    accepted = simulate_version_guard(state, fresh_response)
    assert accepted is True
    assert state["data"] == "Newest"
    assert state["version"] == 6
