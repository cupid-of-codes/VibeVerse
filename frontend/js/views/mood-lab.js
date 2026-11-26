/**
 * VibeVerse AI — Mood Lab View (Mood-to-Story Matching)
 */

import { appState } from '../state.js';
import { api } from '../api.js';
import { renderCard, bindCardActions } from '../components/card.js';

const MOODS = [
    { name: 'Romantic', icon: '🌹', color: '#E879F9' },
    { name: 'Melancholic', icon: '🌧️', color: '#818CF8' },
    { name: 'Nostalgic', icon: '📼', color: '#F4C77A' },
    { name: 'Dreamy', icon: '✨', color: '#A78BFA' },
    { name: 'Mysterious', icon: '🔮', color: '#C084FC' },
    { name: 'Peaceful', icon: '🌿', color: '#34D399' },
    { name: 'Intense', icon: '⚡', color: '#F87171' },
    { name: 'Hopeful', icon: '🌅', color: '#FBBF24' },
    { name: 'Dark', icon: '🌑', color: '#475569' },
    { name: 'Energetic', icon: '🔥', color: '#FB923C' }
];

let selectedMood = 'Dreamy';
let selectedIntensity = 1.0;
let selectedSongIds = [];

export async function renderMoodLabView(container) {
    const catalogSongs = await api.getCatalogSongs(appState.state.preferredLanguage);

    container.innerHTML = `
        <div class="fade-in">
            <div class="mood-lab-header">
                <span class="hero-eyebrow">Acoustic Alchemy • Mood Lab</span>
                <h1 class="mood-lab-title">Synthesize Story from Mood</h1>
                <p style="color:var(--text-secondary); max-width:650px; margin:0 auto; font-size:0.92rem;">
                    Select an emotional frequency or anchor your feelings to specific songs. Our NLP engine distills the aesthetic harmony into cinematic stories.
                </p>
            </div>

            <!-- 10 MOOD PORTALS -->
            <div class="mood-portals-grid" id="mood-portals-container">
                ${MOODS.map(m => `
                    <div class="mood-portal-card ${m.name === selectedMood ? 'selected' : ''}" data-mood="${m.name}">
                        <div class="mood-portal-icon">${m.icon}</div>
                        <div class="mood-portal-name">${m.name}</div>
                    </div>
                `).join('')}
            </div>

            <!-- SONG ANCHOR SELECTOR -->
            <div style="background:var(--bg-surface); border:1px solid var(--border-subtle); border-radius:16px; padding:24px; margin-bottom:32px;">
                <div style="font-weight:600; margin-bottom:12px; font-size:0.95rem;">
                    🎵 Optional: Anchor to Specific Songs
                </div>
                <div style="display:flex; flex-wrap:wrap; gap:8px; max-height:160px; overflow-y:auto; padding-right:8px;">
                    ${catalogSongs.map(s => `
                        <button class="tag-pill btn-song-anchor ${selectedSongIds.includes(s.id) ? 'active' : ''}" data-id="${s.id}" style="cursor:pointer; padding:6px 14px; border:1px solid var(--border-subtle); background:${selectedSongIds.includes(s.id) ? 'var(--accent-violet)' : 'rgba(255,255,255,0.05)'}; color:#fff;">
                            ${s.title} (${s.artist})
                        </button>
                    `).join('')}
                </div>
            </div>

            <!-- DISCOVER MY STORY BUTTON -->
            <div class="mood-action-center">
                <button class="btn-discover-story" id="btn-discover-story">
                    ✨ Discover My Story
                </button>
            </div>

            <!-- STORY RESULTS SECTION -->
            <div id="mood-story-results-area"></div>
        </div>
    `;

    // Bind mood portal clicks
    container.querySelectorAll('.mood-portal-card').forEach(card => {
        card.onclick = () => {
            container.querySelectorAll('.mood-portal-card').forEach(c => c.classList.remove('selected'));
            card.classList.add('selected');
            selectedMood = card.dataset.mood;
        };
    });

    // Bind song anchors
    container.querySelectorAll('.btn-song-anchor').forEach(btn => {
        btn.onclick = () => {
            const id = btn.dataset.id;
            if (selectedSongIds.includes(id)) {
                selectedSongIds = selectedSongIds.filter(x => x !== id);
                btn.style.background = 'rgba(255,255,255,0.05)';
            } else {
                selectedSongIds.push(id);
                btn.style.background = 'var(--accent-violet)';
            }
        };
    });

    // Discover button click
    const discoverBtn = container.querySelector('#btn-discover-story');
    discoverBtn.onclick = async () => {
        discoverBtn.textContent = '⚡ Synthesizing Resonance...';
        discoverBtn.disabled = true;

        try {
            const result = await api.matchMoodToStory(
                selectedSongIds,
                selectedMood,
                selectedIntensity,
                appState.state.preferredLanguage
            );

            renderStoryResults(container.querySelector('#mood-story-results-area'), result);
        } catch (err) {
            console.error('Mood story error:', err);
        } finally {
            discoverBtn.textContent = '✨ Discover My Story';
            discoverBtn.disabled = false;
        }
    };
}

function renderStoryResults(resultsContainer, storyData) {
    if (!resultsContainer || !storyData) return;

    resultsContainer.innerHTML = `
        <div class="fade-in" style="margin-top:20px;">
            <div style="background:linear-gradient(135deg, rgba(167,139,250,0.15), rgba(77,235,255,0.1)); border:1px solid var(--accent-violet); border-radius:16px; padding:24px 32px; margin-bottom:32px;">
                <span class="hero-eyebrow">Derived Story Archetype</span>
                <h2 style="font-family:var(--font-display); font-size:1.6rem; color:#fff; margin:6px 0;">${storyData.story_archetype}</h2>
                <p style="color:var(--text-secondary); font-size:0.9rem;">${storyData.explanation}</p>
            </div>

            <div class="section-header">
                <h3 class="section-title">🎬 Resonant Movies</h3>
            </div>
            <div class="card-grid">
                ${storyData.matching_movies.map(m => renderCard(m, 'movie')).join('')}
            </div>

            <div class="section-header" style="margin-top:32px;">
                <h3 class="section-title">📺 Resonant Series</h3>
            </div>
            <div class="card-grid">
                ${storyData.matching_series.map(s => renderCard(s, 'series')).join('')}
            </div>
        </div>
    `;

    bindCardActions(resultsContainer);
}
