/**
 * VibeVerse AI — Crossovers View (Cross-Domain Intelligence Hub)
 */

import { appState } from '../state.js';
import { renderCard, bindCardActions } from '../components/card.js';

export function renderCrossoversView(container) {
    const recs = appState.state.recommendations || {};
    const movies = recs.musicToMovies || [];
    const series = recs.musicToSeries || [];
    const reverse = recs.cinemaToMusic || [];

    container.innerHTML = `
        <div class="fade-in">
            <div style="margin-bottom:32px;">
                <h1 style="font-family:var(--font-display); font-size:1.8rem; margin-bottom:8px;">
                    🌌 Cross-Domain Recommendations
                </h1>
                <p style="color:var(--text-secondary); font-size:0.92rem;">
                    Discovering the hidden neurological and emotional connections between the songs you listen to and the cinema you love.
                </p>
            </div>

            <!-- MUSIC TO MOVIES -->
            <div class="section-header">
                <h2 class="section-title">
                    <span>🎬 Music ➔ Movies (${movies.length} Results)</span>
                </h2>
            </div>
            <div class="card-grid">
                ${movies.length ? movies.map(m => renderCard(m, 'movie')).join('') : '<p style="color:var(--text-muted)">Add favorite songs to generate recommendations.</p>'}
            </div>

            <!-- MUSIC TO SERIES -->
            <div class="section-header" style="margin-top:40px;">
                <h2 class="section-title">
                    <span>📺 Music ➔ Web Series (${series.length} Results)</span>
                </h2>
            </div>
            <div class="card-grid">
                ${series.length ? series.map(s => renderCard(s, 'series')).join('') : '<p style="color:var(--text-muted)">Add favorite songs to generate recommendations.</p>'}
            </div>

            <!-- CINEMA TO MUSIC -->
            <div class="section-header" style="margin-top:40px;">
                <h2 class="section-title">
                    <span>🎵 Reverse: Cinema ➔ Music (${reverse.length} Results)</span>
                </h2>
            </div>
            <div class="card-grid">
                ${reverse.length ? reverse.map(s => renderCard(s, 'song')).join('') : '<p style="color:var(--text-muted)">Add favorite movies or series to reveal reverse recommendations.</p>'}
            </div>
        </div>
    `;

    bindCardActions(container);
}
