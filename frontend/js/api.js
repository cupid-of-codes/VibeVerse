/**
 * VibeVerse AI — API Client Layer
 * Handles backend communication with request sequencing, AbortController cancellation,
 * and automatic state dispatching.
 */

import { appState } from './state.js';

const BASE_URL = window.location.origin;

class ApiClient {
    constructor() {
        this.controllers = new Map();
        this.requestSeq = 0;
    }

    /**
     * Cancel any active in-flight request for a given key.
     */
    _getSignal(key) {
        if (this.controllers.has(key)) {
            try {
                this.controllers.get(key).abort();
            } catch (e) {}
        }
        const controller = new AbortController();
        this.controllers.set(key, controller);
        return controller.signal;
    }

    async _request(endpoint, options = {}, key = 'default') {
        const signal = this._getSignal(key);
        const seq = ++this.requestSeq;

        try {
            const res = await fetch(`${BASE_URL}${endpoint}`, {
                ...options,
                signal,
                headers: {
                    'Content-Type': 'application/json',
                    ...(options.headers || {})
                }
            });

            if (!res.ok) {
                const errorData = await res.json().catch(() => ({}));
                throw new Error(errorData.detail || `Request failed with status ${res.status}`);
            }

            const data = await res.json();
            return { data, seq };
        } catch (err) {
            if (err.name === 'AbortError') {
                console.log(`[API] Request to ${endpoint} aborted (superseded).`);
                return null;
            }
            throw err;
        }
    }

    // --- Preferences ---
    async getPreferences() {
        const result = await this._request('/api/preferences', { method: 'GET' }, 'pref');
        if (result?.data) {
            appState.setPreferencesState(result.data);
        }
        return result?.data;
    }

    async addPreferenceItem(itemId, itemType, interaction = 'favorite', rating = null) {
        appState.setStatus(true, 'Updating your Vibe Profile...');
        try {
            const result = await this._request('/api/preferences/items', {
                method: 'POST',
                body: JSON.stringify({ item_id: itemId, item_type: itemType, interaction, rating })
            }, 'pref_mutate');

            if (result?.data) {
                appState.setPreferencesState(result.data);
                // Synchronously trigger profile refresh
                await this.getProfile();
                await this.refreshAllRecommendations();
                appState.setStatus(false, 'Your entertainment universe has been updated.');
            }
            return result?.data;
        } catch (err) {
            appState.setStatus(false, 'Update failed. Retaining last saved state.');
            throw err;
        }
    }

    async removePreferenceItem(itemId, itemType) {
        appState.setStatus(true, 'Recalibrating taste universe...');
        try {
            const result = await this._request(
                `/api/preferences/items/${encodeURIComponent(itemId)}?item_type=${encodeURIComponent(itemType)}`,
                { method: 'DELETE' },
                'pref_mutate'
            );

            if (result?.data) {
                appState.setPreferencesState(result.data);
                await this.getProfile();
                await this.refreshAllRecommendations();
                appState.setStatus(false, 'Item removed. Vibe profile recalibrated.');
            }
            return result?.data;
        } catch (err) {
            appState.setStatus(false, 'Failed to remove item.');
            throw err;
        }
    }

    async updateRating(itemId, itemType, rating) {
        appState.setStatus(true, 'Re-weighting recommendation signals...');
        try {
            const result = await this._request('/api/preferences/ratings', {
                method: 'POST',
                body: JSON.stringify({ item_id: itemId, item_type: itemType, rating })
            }, 'pref_mutate');

            if (result?.data) {
                appState.setPreferencesState(result.data);
                await this.getProfile();
                await this.refreshAllRecommendations();
                appState.setStatus(false, 'Rating saved. Weights updated.');
            }
            return result?.data;
        } catch (err) {
            appState.setStatus(false, 'Failed to update rating.');
            throw err;
        }
    }

    async updateLanguage(preferredLanguage) {
        appState.setStatus(true, `Filtering universe by ${preferredLanguage}...`);
        try {
            const result = await this._request('/api/preferences/language', {
                method: 'PUT',
                body: JSON.stringify({ preferred_language: preferredLanguage })
            }, 'lang');

            if (result?.data) {
                appState.setPreferencesState(result.data);
                await this.refreshAllRecommendations(preferredLanguage);
                appState.setStatus(false, `Showing ${preferredLanguage} entertainment.`);
            }
            return result?.data;
        } catch (err) {
            appState.setStatus(false, 'Failed to update language.');
            throw err;
        }
    }

    // --- Profile & Personalities ---
    async getProfile() {
        const result = await this._request('/api/profile', { method: 'GET' }, 'profile');
        if (result?.data) {
            appState.setProfileState(result.data);
        }
        return result?.data;
    }

    // --- Recommendations ---
    async getMusicToMovies(language = null) {
        const langParam = language ? `?language=${encodeURIComponent(language)}` : '';
        const result = await this._request(`/api/recommendations/music-to-movies${langParam}`, { method: 'GET' }, 'rec_m2m');
        if (result?.data) {
            appState.setRecommendations('music_to_movies', result.data);
        }
        return result?.data;
    }

    async getMusicToSeries(language = null) {
        const langParam = language ? `?language=${encodeURIComponent(language)}` : '';
        const result = await this._request(`/api/recommendations/music-to-series${langParam}`, { method: 'GET' }, 'rec_m2s');
        if (result?.data) {
            appState.setRecommendations('music_to_series', result.data);
        }
        return result?.data;
    }

    async getCinemaToMusic(language = null) {
        const langParam = language ? `?language=${encodeURIComponent(language)}` : '';
        const result = await this._request(`/api/recommendations/cinema-to-music${langParam}`, { method: 'GET' }, 'rec_c2m');
        if (result?.data) {
            appState.setRecommendations('cinema_to_music', result.data);
        }
        return result?.data;
    }

    async refreshAllRecommendations(language = null) {
        const targetLang = language || appState.state.preferredLanguage;
        await Promise.all([
            this.getMusicToMovies(targetLang),
            this.getMusicToSeries(targetLang),
            this.getCinemaToMusic(targetLang)
        ]);
    }

    // --- Mood Lab ---
    async matchMoodToStory(songIds, manualMood = null, intensity = 1.0, language = 'All Languages') {
        appState.setStatus(true, 'Synthesizing story from mood resonance...');
        try {
            const result = await this._request('/api/recommendations/mood-to-story', {
                method: 'POST',
                body: JSON.stringify({
                    song_ids: songIds,
                    manual_mood: manualMood,
                    intensity,
                    language
                })
            }, 'mood_lab');
            appState.setStatus(false, 'Story discovered!');
            return result?.data;
        } catch (err) {
            appState.setStatus(false, 'Mood matching failed.');
            throw err;
        }
    }

    // --- Search & Catalog ---
    async search(query, category = 'all', language = 'All Languages') {
        const q = encodeURIComponent(query);
        const cat = encodeURIComponent(category);
        const lang = encodeURIComponent(language);
        const result = await this._request(
            `/api/search?q=${q}&category=${cat}&language=${lang}`,
            { method: 'GET' },
            'search'
        );
        return result?.data || [];
    }

    async getCatalogSongs(language = null) {
        const langParam = language ? `?language=${encodeURIComponent(language)}` : '';
        const result = await this._request(`/api/catalog/songs${langParam}`, { method: 'GET' }, 'cat_songs');
        return result?.data || [];
    }

    async getCatalogCinema(itemType = null, language = null) {
        const params = [];
        if (itemType) params.push(`item_type=${encodeURIComponent(itemType)}`);
        if (language) params.push(`language=${encodeURIComponent(language)}`);
        const queryStr = params.length ? `?${params.join('&')}` : '';
        const result = await this._request(`/api/catalog/cinema${queryStr}`, { method: 'GET' }, 'cat_cinema');
        return result?.data || [];
    }

    // --- Collections ---
    async getCollections() {
        const result = await this._request('/api/collections', { method: 'GET' }, 'collections');
        if (result?.data) {
            appState.setCollections(result.data);
        }
        return result?.data || [];
    }

    async saveToCollection(item) {
        const payload = {
            item_id: item.id || item.item_id,
            item_type: item.item_type,
            title: item.title,
            subtitle: item.subtitle || item.artist || item.director || '',
            language: item.language,
            metadata: {
                genres: item.genres || [],
                moods: item.moods || item.mood_tags || []
            }
        };
        const result = await this._request('/api/collections', {
            method: 'POST',
            body: JSON.stringify(payload)
        }, 'coll_add');
        await this.getCollections();
        return result?.data;
    }

    async removeFromCollection(itemId, itemType) {
        await this._request(
            `/api/collections/${encodeURIComponent(itemId)}?item_type=${encodeURIComponent(itemType)}`,
            { method: 'DELETE' },
            'coll_del'
        );
        await this.getCollections();
    }
}

export const api = new ApiClient();
