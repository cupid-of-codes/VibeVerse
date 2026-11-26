/**
 * VibeVerse AI — Universe Dashboard View
 */

import { appState } from '../state.js';
import { renderCard, bindCardActions } from '../components/card.js';

export function renderUniverseView(container) {
    const prof = appState.state.musicProfile || {};
    const entProf = appState.state.entertainmentProfile || {};
    const recs = appState.state.recommendations || {};

    const movies = (recs.musicToMovies || []).slice(0, 4);
    const series = (recs.musicToSeries || []).slice(0, 4);
    const reverseMusic = (recs.cinemaToMusic || []).slice(0, 4);

    container.innerHTML = `
        <div class="fade-in">
            <!-- VIBE ORB HERO -->
            <div class="hero-vibe-container">
                <div class="vibe-orb-wrapper">
                    <canvas id="vibe-orb-canvas" width="140" height="140"></canvas>
                </div>
                <div class="hero-info-block">
                    <span class="hero-eyebrow">Your Entertainment Universe • Version ${appState.state.version}</span>
                    <h1 class="hero-personality-title">${prof.primary_personality || 'Cosmic Voyager'}</h1>
                    <p class="hero-tagline">${prof.tagline || 'Tune your entertainment frequencies by adding songs, movies, and series.'}</p>
                </div>
                <div class="hero-metrics-grid">
                    <div class="hero-metric-card">
                        <div class="metric-val">${Math.round((prof.energy || 0.5) * 100)}%</div>
                        <div class="metric-lbl">Energy</div>
                    </div>
                    <div class="hero-metric-card">
                        <div class="metric-val">${Math.round((prof.valence || 0.5) * 100)}%</div>
                        <div class="metric-lbl">Valence</div>
                    </div>
                    <div class="hero-metric-card">
                        <div class="metric-val">${Math.round((prof.diversity_score || 0.4) * 100)}%</div>
                        <div class="metric-lbl">Diversity</div>
                    </div>
                </div>
            </div>

            <!-- RECOMMENDED CINEMA FROM MUSIC -->
            <div class="section-header">
                <h2 class="section-title">
                    <span>⚡ Cross-Domain: Music ➔ Movies</span>
                </h2>
                <span style="font-size: 0.82rem; color: var(--text-muted);">Dynamically ranked from your music favorites</span>
            </div>
            <div class="card-grid" id="universe-movies-grid">
                ${movies.length ? movies.map(m => renderCard(m, 'movie')).join('') : '<p style="color:var(--text-muted)">Add favorite songs to generate personalized cinematic matches.</p>'}
            </div>

            <!-- RECOMMENDED SERIES FROM MUSIC -->
            <div class="section-header">
                <h2 class="section-title">
                    <span>📺 Cross-Domain: Music ➔ Web Series</span>
                </h2>
            </div>
            <div class="card-grid" id="universe-series-grid">
                ${series.length ? series.map(s => renderCard(s, 'series')).join('') : '<p style="color:var(--text-muted)">Add songs to discover immersive serialized stories.</p>'}
            </div>

            <!-- REVERSE RECOMMENDATIONS: CINEMA TO MUSIC -->
            <div class="section-header">
                <h2 class="section-title">
                    <span>🎵 Reverse Discovery: Cinema ➔ Music</span>
                </h2>
                <span style="font-size: 0.82rem; color: var(--text-muted);">Soundtracks & songs tailored to your cinema taste</span>
            </div>
            <div class="card-grid" id="universe-reverse-grid">
                ${reverseMusic.length ? reverseMusic.map(m => renderCard(m, 'song')).join('') : '<p style="color:var(--text-muted)">Add movies or web series to reveal resonant music tracks.</p>'}
            </div>
        </div>
    `;

    bindCardActions(container);
}
