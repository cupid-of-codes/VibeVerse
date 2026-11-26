/**
 * VibeVerse AI — My Vibe (Music Personality Analyzer & Song Preferences)
 */

import { appState } from '../state.js';
import { api } from '../api.js';
import { renderCard, bindCardActions } from '../components/card.js';

export async function renderMyVibeView(container) {
    const prof = appState.state.musicProfile || {};
    const favoriteSongs = appState.state.items.filter(it => it.item_type === 'song');
    
    // Load catalog songs for discovery
    const catalogSongs = await api.getCatalogSongs(appState.state.preferredLanguage);

    container.innerHTML = `
        <div class="fade-in">
            <!-- ARCHETYPE BANNER -->
            <div style="background:var(--bg-elevated); border:1px solid var(--border-subtle); border-radius:16px; padding:28px 32px; margin-bottom:32px;">
                <div style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.08em; color:var(--accent-violet); margin-bottom:6px;">
                    Active Music Personality • v${appState.state.version}
                </div>
                <h1 style="font-family:var(--font-display); font-size:1.8rem; margin-bottom:8px;">
                    ${prof.primary_personality || 'Cosmic Voyager'}
                    <span style="font-size:1.1rem; color:var(--accent-cyan); font-weight:normal;"> / ${prof.secondary_personality || 'Uncharted Melody'}</span>
                </h1>
                <p style="color:var(--text-secondary); max-width:700px; font-size:0.92rem; line-height:1.5;">
                    ${prof.archetype_description || 'Your acoustic profile adapts as you like, rate, and explore new music.'}
                </p>
                <div style="display:flex; gap:16px; margin-top:18px; flex-wrap:wrap;">
                    ${(prof.top_genres || []).map(g => `<span class="tag-pill" style="background:rgba(167,139,250,0.15); color:var(--accent-violet)">${g}</span>`).join('')}
                    ${(prof.top_artists || []).map(a => `<span class="tag-pill">${a}</span>`).join('')}
                </div>
            </div>

            <!-- FAVORITE SONGS (ACTIVE PREFERENCES) -->
            <div class="section-header">
                <h2 class="section-title">
                    <span>❤️ Your Favorite Songs (${favoriteSongs.length})</span>
                </h2>
                <span style="font-size: 0.82rem; color: var(--text-muted);">Directly shapes cross-domain cinema matching</span>
            </div>
            <div class="card-grid" id="my-vibe-favs-grid">
                ${favoriteSongs.length 
                    ? favoriteSongs.map(s => renderCard({ ...s, id: s.item_id }, 'song')).join('')
                    : '<p style="color:var(--text-muted); padding:20px;">No favorite songs yet. Add songs below to calibrate your Vibe Profile!</p>'}
            </div>

            <!-- DISCOVERY CATALOG -->
            <div class="section-header" style="margin-top:40px;">
                <h2 class="section-title">
                    <span>🎧 Explore Bilingual Songs (English & Hindi)</span>
                </h2>
            </div>
            <div class="card-grid" id="my-vibe-catalog-grid">
                ${catalogSongs.map(s => renderCard(s, 'song')).join('')}
            </div>
        </div>
    `;

    bindCardActions(container);
}
