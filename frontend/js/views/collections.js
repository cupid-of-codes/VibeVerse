/**
 * VibeVerse AI — Saved Collections View
 */

import { appState } from '../state.js';
import { api } from '../api.js';
import { renderCard, bindCardActions } from '../components/card.js';

export function renderCollectionsView(container) {
    const collections = appState.state.collections || [];

    container.innerHTML = `
        <div class="fade-in">
            <div style="margin-bottom:32px;">
                <span class="hero-eyebrow">Offline Persistent Library</span>
                <h1 style="font-family:var(--font-display); font-size:1.8rem; margin-top:4px;">
                    ⭐ Saved Entertainment & Soundtracks (${collections.length})
                </h1>
                <p style="color:var(--text-secondary); font-size:0.92rem;">
                    Your personal sanctuary of preserved songs, cinematic films, and resonant recommendations.
                </p>
            </div>

            <div class="card-grid" id="collections-grid">
                ${collections.length 
                    ? collections.map(c => renderCard({
                        id: c.item_id,
                        item_type: c.item_type,
                        title: c.title,
                        director_or_artist: c.subtitle,
                        language: c.language || 'Global',
                        genres: c.metadata?.genres || [],
                        moods: c.metadata?.moods || []
                    }, c.item_type)).join('')
                    : '<p style="color:var(--text-muted); padding:20px;">Your saved library is empty. Click the star icon on any card to save it here!</p>'}
            </div>
        </div>
    `;

    bindCardActions(container);
}
