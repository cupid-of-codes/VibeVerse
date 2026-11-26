/**
 * VibeVerse AI — Cinema View (Movies & Web Series Preferences & Discovery)
 */

import { appState } from '../state.js';
import { api } from '../api.js';
import { renderCard, bindCardActions } from '../components/card.js';

export async function renderCinemaView(container) {
    const favoriteCinema = appState.state.items.filter(it => it.item_type in { movie: 1, series: 1 });
    
    // Load catalog cinema
    const catalogMovies = await api.getCatalogCinema('movie', appState.state.preferredLanguage);
    const catalogSeries = await api.getCatalogCinema('series', appState.state.preferredLanguage);

    container.innerHTML = `
        <div class="fade-in">
            <!-- CINEMA FAVORITES -->
            <div class="section-header">
                <h2 class="section-title">
                    <span>🎬 Your Cinema & Series Favorites (${favoriteCinema.length})</span>
                </h2>
                <span style="font-size:0.82rem; color:var(--text-muted)">Shapes reverse music recommendations & entertainment profile</span>
            </div>
            <div class="card-grid" id="cinema-favs-grid">
                ${favoriteCinema.length 
                    ? favoriteCinema.map(c => renderCard({ ...c, id: c.item_id }, c.item_type)).join('')
                    : '<p style="color:var(--text-muted); padding:20px;">No cinema favorites yet. Like or rate titles below to awaken your entertainment profile!</p>'}
            </div>

            <!-- BROWSE MOVIES -->
            <div class="section-header" style="margin-top:40px;">
                <h2 class="section-title">
                    <span>🎥 Bilingual Movies (English & Hindi)</span>
                </h2>
            </div>
            <div class="card-grid">
                ${catalogMovies.map(m => renderCard(m, 'movie')).join('')}
            </div>

            <!-- BROWSE SERIES -->
            <div class="section-header" style="margin-top:40px;">
                <h2 class="section-title">
                    <span>📺 Bingeable Web Series (English & Hindi)</span>
                </h2>
            </div>
            <div class="card-grid">
                ${catalogSeries.map(s => renderCard(s, 'series')).join('')}
            </div>
        </div>
    `;

    bindCardActions(container);
}
