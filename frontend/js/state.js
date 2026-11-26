/**
 * VibeVerse AI — Centralized Reactive State Manager
 * The authoritative client-side Single Source of Truth.
 * Enforces version guards and prevents asynchronous race conditions.
 */

class StateManager {
    constructor() {
        this.state = {
            version: 0,
            preferredLanguage: 'All Languages',
            selectedMoods: [],
            items: [], // [{ item_id, item_type, interaction, rating, title, ... }]
            musicProfile: null,
            entertainmentProfile: null,
            analytics: null,
            recommendations: {
                musicToMovies: [],
                musicToSeries: [],
                cinemaToMusic: []
            },
            collections: [],
            activeTab: 'universe',
            isUpdating: false,
            statusMessage: 'Ready',
            error: null
        };

        this.listeners = new Set();
    }

    /**
     * Subscribe to state changes.
     * @param {Function} listener (state, eventType) => void
     * @returns {Function} unsubscribe function
     */
    subscribe(listener) {
        this.listeners.add(listener);
        return () => this.listeners.delete(listener);
    }

    notify(eventType = 'STATE_CHANGED') {
        for (const listener of this.listeners) {
            try {
                listener(this.state, eventType);
            } catch (err) {
                console.error('[StateManager] Listener error:', err);
            }
        }
    }

    /**
     * Atomically update state with strict version check.
     * Rejects stale responses whose version is older than current client version.
     */
    setPreferencesState(payload) {
        if (!payload) return;
        const incomingVersion = payload.current_version || payload.preference_version;

        if (incomingVersion !== undefined && incomingVersion < this.state.version) {
            console.warn(`[StateManager] Discarding stale response: v${incomingVersion} < current v${this.state.version}`);
            return false;
        }

        if (incomingVersion !== undefined) {
            this.state.version = incomingVersion;
        }

        if (payload.preferred_language) {
            this.state.preferredLanguage = payload.preferred_language;
        }

        if (payload.selected_moods) {
            this.state.selectedMoods = payload.selected_moods;
        }

        if (Array.isArray(payload.items)) {
            this.state.items = payload.items;
        }

        this.notify('PREFERENCES_UPDATED');
        return true;
    }

    setProfileState(payload) {
        if (!payload) return;
        const incomingVersion = payload.preference_version;

        if (incomingVersion !== undefined && incomingVersion < this.state.version) {
            console.warn(`[StateManager] Discarding stale profile: v${incomingVersion} < current v${this.state.version}`);
            return false;
        }

        if (incomingVersion !== undefined) {
            this.state.version = incomingVersion;
        }

        this.state.musicProfile = payload.music_profile || this.state.musicProfile;
        this.state.entertainmentProfile = payload.entertainment_profile || this.state.entertainmentProfile;
        this.state.analytics = payload.analytics || this.state.analytics;

        this.notify('PROFILE_UPDATED');
        return true;
    }

    setRecommendations(recType, payload) {
        if (!payload) return;
        const incomingVersion = payload.preference_version;

        if (incomingVersion !== undefined && incomingVersion < this.state.version) {
            console.warn(`[StateManager] Discarding stale recommendations: v${incomingVersion} < current v${this.state.version}`);
            return false;
        }

        if (recType === 'music_to_movies') {
            this.state.recommendations.musicToMovies = payload.results || [];
        } else if (recType === 'music_to_series') {
            this.state.recommendations.musicToSeries = payload.results || [];
        } else if (recType === 'cinema_to_music') {
            this.state.recommendations.cinemaToMusic = payload.results || [];
        }

        this.notify('RECOMMENDATIONS_UPDATED');
        return true;
    }

    setCollections(collectionsList) {
        this.state.collections = collectionsList || [];
        this.notify('COLLECTIONS_UPDATED');
    }

    setStatus(isUpdating, message = '') {
        this.state.isUpdating = isUpdating;
        this.state.statusMessage = message;
        this.notify('STATUS_CHANGED');
    }

    setActiveTab(tabName) {
        this.state.activeTab = tabName;
        this.notify('TAB_CHANGED');
    }

    // Helper queries
    isItemFavorite(itemId, itemType) {
        return this.state.items.some(
            it => it.item_id === itemId && it.item_type === itemType && it.interaction === 'favorite'
        );
    }

    isItemLiked(itemId, itemType) {
        return this.state.items.some(
            it => it.item_id === itemId && it.item_type === itemType && it.interaction === 'liked'
        );
    }

    isItemDisliked(itemId, itemType) {
        return this.state.items.some(
            it => it.item_id === itemId && it.item_type === itemType && it.interaction === 'disliked'
        );
    }

    getItemRating(itemId, itemType) {
        const item = this.state.items.find(
            it => it.item_id === itemId && it.item_type === itemType
        );
        return item ? item.rating : null;
    }

    isSavedInCollection(itemId, itemType) {
        return this.state.collections.some(
            c => c.item_id === itemId && c.item_type === itemType
        );
    }
}

export const appState = new StateManager();
