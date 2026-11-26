/**
 * VibeVerse AI — Analytics View (Chart.js Interactive Visualizations)
 */

import { appState } from '../state.js';

let musicGenreChart = null;
let cinemaGenreChart = null;
let moodChart = null;
let languageChart = null;

export function renderAnalyticsView(container) {
    const analytics = appState.state.analytics || {};
    const musicGenres = analytics.music_genres || {};
    const cinemaGenres = analytics.cinema_genres || {};
    const moods = analytics.moods || {};
    const languages = analytics.languages || { English: 50, Hindi: 50 };
    const audioVibe = analytics.audio_vibe || { energy: 0.5, valence: 0.5, tempo: 100 };

    container.innerHTML = `
        <div class="fade-in">
            <div style="margin-bottom:32px;">
                <span class="hero-eyebrow">Calculated Insights • Version ${appState.state.version}</span>
                <h1 style="font-family:var(--font-display); font-size:1.8rem; margin-top:4px;">
                    📊 Entertainment Intelligence Analytics
                </h1>
                <p style="color:var(--text-secondary); font-size:0.92rem;">
                    Real-time feature distributions and cross-domain taste analytics computed from your active entertainment preferences.
                </p>
            </div>

            <!-- ANALYTICS CARDS GRID -->
            <div class="analytics-grid">
                <!-- Music Genres -->
                <div class="chart-card">
                    <h3 class="chart-title">🎵 Music Genre Spectrum</h3>
                    <div style="height:260px;">
                        <canvas id="chart-music-genres"></canvas>
                    </div>
                </div>

                <!-- Cinema Genres -->
                <div class="chart-card">
                    <h3 class="chart-title">🎬 Cinema & Series Genres</h3>
                    <div style="height:260px;">
                        <canvas id="chart-cinema-genres"></canvas>
                    </div>
                </div>

                <!-- Mood Breakdown -->
                <div class="chart-card">
                    <h3 class="chart-title">✨ Emotional Mood Frequencies</h3>
                    <div style="height:260px;">
                        <canvas id="chart-moods"></canvas>
                    </div>
                </div>

                <!-- Language Distribution -->
                <div class="chart-card">
                    <h3 class="chart-title">🌐 Bilingual Distribution (EN vs HI)</h3>
                    <div style="height:260px;">
                        <canvas id="chart-languages"></canvas>
                    </div>
                </div>
            </div>
        </div>
    `;

    // Render Chart.js charts
    initCharts(musicGenres, cinemaGenres, moods, languages);
}

function initCharts(musicGenres, cinemaGenres, moods, languages) {
    if (typeof Chart === 'undefined') return;

    // Destroy any existing chart instances
    [musicGenreChart, cinemaGenreChart, moodChart, languageChart].forEach(c => {
        if (c) c.destroy();
    });

    // 1. Music Genres Horizontal Bar
    const mgLabels = Object.keys(musicGenres).length ? Object.keys(musicGenres).slice(0, 6) : ['Synthpop', 'Bollywood', 'Sufi', 'Rock'];
    const mgData = Object.keys(musicGenres).length ? Object.values(musicGenres).slice(0, 6) : [3, 2, 2, 1];
    const ctxMG = document.getElementById('chart-music-genres');
    if (ctxMG) {
        musicGenreChart = new Chart(ctxMG, {
            type: 'bar',
            data: {
                labels: mgLabels,
                datasets: [{
                    label: 'Affinity Score',
                    data: mgData,
                    backgroundColor: 'rgba(167, 139, 250, 0.65)',
                    borderColor: '#A78BFA',
                    borderWidth: 1,
                    borderRadius: 6
                }]
            },
            options: chartOptions()
        });
    }

    // 2. Cinema Genres Horizontal Bar
    const cgLabels = Object.keys(cinemaGenres).length ? Object.keys(cinemaGenres).slice(0, 6) : ['Sci-Fi', 'Neo-Noir', 'Drama', 'Musical'];
    const cgData = Object.keys(cinemaGenres).length ? Object.values(cinemaGenres).slice(0, 6) : [4, 3, 2, 2];
    const ctxCG = document.getElementById('chart-cinema-genres');
    if (ctxCG) {
        cinemaGenreChart = new Chart(ctxCG, {
            type: 'bar',
            data: {
                labels: cgLabels,
                datasets: [{
                    label: 'Cinema Weight',
                    data: cgData,
                    backgroundColor: 'rgba(77, 235, 255, 0.65)',
                    borderColor: '#4DEBFF',
                    borderWidth: 1,
                    borderRadius: 6
                }]
            },
            options: chartOptions()
        });
    }

    // 3. Mood Radar
    const moodLabels = Object.keys(moods).length ? Object.keys(moods).slice(0, 6) : ['Romantic', 'Melancholic', 'Dreamy', 'Intense', 'Hopeful'];
    const moodData = Object.keys(moods).length ? Object.values(moods).slice(0, 6) : [4, 3, 3, 2, 2];
    const ctxMood = document.getElementById('chart-moods');
    if (ctxMood) {
        moodChart = new Chart(ctxMood, {
            type: 'polarArea',
            data: {
                labels: moodLabels,
                datasets: [{
                    data: moodData,
                    backgroundColor: [
                        'rgba(232, 121, 249, 0.6)',
                        'rgba(167, 139, 250, 0.6)',
                        'rgba(77, 235, 255, 0.6)',
                        'rgba(244, 199, 122, 0.6)',
                        'rgba(52, 211, 153, 0.6)'
                    ],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { position: 'bottom', labels: { color: '#A5A7BB' } } },
                scales: { r: { grid: { color: 'rgba(255,255,255,0.08)' }, ticks: { display: false } } }
            }
        });
    }

    // 4. Bilingual Doughnut
    const ctxLang = document.getElementById('chart-languages');
    if (ctxLang) {
        languageChart = new Chart(ctxLang, {
            type: 'doughnut',
            data: {
                labels: ['English', 'Hindi'],
                datasets: [{
                    data: [languages.English || 50, languages.Hindi || 50],
                    backgroundColor: ['#A78BFA', '#4DEBFF'],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'bottom', labels: { color: '#A5A7BB' } }
                },
                cutout: '70%'
            }
        });
    }
}

function chartOptions() {
    return {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: { display: false }
        },
        scales: {
            x: {
                grid: { color: 'rgba(255,255,255,0.05)' },
                ticks: { color: '#A5A7BB' }
            },
            y: {
                grid: { color: 'rgba(255,255,255,0.05)' },
                ticks: { color: '#A5A7BB' }
            }
        }
    };
}
