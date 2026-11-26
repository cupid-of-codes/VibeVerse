/**
 * VibeVerse AI — Main Application Orchestrator
 */

import { appState } from './state.js';
import { api } from './api.js';
import { VibeOrb } from './vibe-orb.js';

import { renderUniverseView } from './views/universe.js';
import { renderMyVibeView } from './views/my-vibe.js';
import { renderCinemaView } from './views/cinema.js';
import { renderCrossoversView } from './views/crossovers.js';
import { renderMoodLabView } from './views/mood-lab.js';
import { renderAnalyticsView } from './views/analytics.js';
import { renderCollectionsView } from './views/collections.js';
import { renderCard, bindCardActions } from './components/card.js';

let vibeOrbInstance = null;

async function initApp() {
    console.log('[VibeVerse] Initializing platform...');

    // 1. Setup Navigation Listeners
    setupNavigation();

    // 2. Setup Language Switcher
    setupLanguageSelector();

    // 3. Setup Universal Search
    setupSearch();

    // 4. Setup State Subscription for Dynamic UI Updates
    setupStateSubscriber();

    // 5. Initial Data Hydration
    try {
        await Promise.all([
            api.getPreferences(),
            api.getProfile(),
            api.refreshAllRecommendations(),
            api.getCollections()
        ]);
    } catch (err) {
        console.error('[VibeVerse] Initial data fetch error:', err);
    }

    // 6. Render Initial View
    renderCurrentView();
}

function setupNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    navItems.forEach(item => {
        item.addEventListener('click', () => {
            navItems.forEach(i => i.classList.remove('active'));
            item.classList.add('active');
            const targetTab = item.dataset.tab;
            appState.setActiveTab(targetTab);
            renderCurrentView();
        });
    });
}

function setupLanguageSelector() {
    const langBtns = document.querySelectorAll('.lang-btn');
    langBtns.forEach(btn => {
        btn.addEventListener('click', async () => {
            langBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            const lang = btn.dataset.lang;
            await api.updateLanguage(lang);
        });
    });
}

function setupSearch() {
    const searchInput = document.getElementById('global-search-input');
    const searchOverlay = document.getElementById('search-results-overlay');
    const searchGrid = document.getElementById('search-results-grid');
    const closeBtn = document.getElementById('close-search-overlay');

    let debounceTimer = null;

    if (!searchInput) return;

    searchInput.addEventListener('input', (e) => {
        clearTimeout(debounceTimer);
        const query = e.target.value.trim();

        if (!query) {
            if (searchOverlay) searchOverlay.style.display = 'none';
            return;
        }

        debounceTimer = setTimeout(async () => {
            const results = await api.search(query, 'all', appState.state.preferredLanguage);
            if (searchOverlay && searchGrid) {
                searchOverlay.style.display = 'block';
                if (results.length) {
                    searchGrid.innerHTML = results.map(r => renderCard(r, r.item_type)).join('');
                    bindCardActions(searchGrid);
                } else {
                    searchGrid.innerHTML = '<p style="color:var(--text-muted); padding:20px;">No matching entertainment or music found.</p>';
                }
            }
        }, 250);
    });

    if (closeBtn && searchOverlay) {
        closeBtn.onclick = () => {
            searchOverlay.style.display = 'none';
            searchInput.value = '';
        };
    }
}

function setupStateSubscriber() {
    const toast = document.getElementById('global-toast');
    const toastMsg = document.getElementById('toast-message');
    const syncDot = document.getElementById('sync-status-dot');
    const syncText = document.getElementById('sync-status-text');

    appState.subscribe((state, eventType) => {
        // Sync indicator
        if (syncText) {
            syncText.textContent = `Vibe v${state.version} • Synchronized`;
        }
        if (syncDot) {
            if (state.isUpdating) {
                syncDot.classList.add('pulsing');
            } else {
                syncDot.classList.remove('pulsing');
            }
        }

        // Global Toast notification
        if (toast && toastMsg) {
            if (state.isUpdating || state.statusMessage !== 'Ready') {
                toastMsg.textContent = state.statusMessage;
                toast.classList.add('visible');
                if (!state.isUpdating) {
                    setTimeout(() => toast.classList.remove('visible'), 2800);
                }
            }
        }

        // Live VibeOrb update
        if (vibeOrbInstance && state.musicProfile) {
            vibeOrbInstance.updateData(state.musicProfile);
        }

        // Automatically re-render active view if preferences or recs updated
        if (['PREFERENCES_UPDATED', 'RECOMMENDATIONS_UPDATED', 'COLLECTIONS_UPDATED'].includes(eventType)) {
            renderCurrentView();
        }
    });
}

function renderCurrentView() {
    const mainViewContainer = document.getElementById('main-view-container');
    if (!mainViewContainer) return;

    const activeTab = appState.state.activeTab;

    if (activeTab === 'universe') {
        renderUniverseView(mainViewContainer);
        // Initialize or update VibeOrb canvas
        setTimeout(() => {
            const canvas = document.getElementById('vibe-orb-canvas');
            if (canvas && !vibeOrbInstance) {
                vibeOrbInstance = new VibeOrb('vibe-orb-canvas');
            }
            if (vibeOrbInstance && appState.state.musicProfile) {
                vibeOrbInstance.updateData(appState.state.musicProfile);
            }
        }, 50);
    } else if (activeTab === 'my-vibe') {
        renderMyVibeView(mainViewContainer);
    } else if (activeTab === 'cinema') {
        renderCinemaView(mainViewContainer);
    } else if (activeTab === 'crossovers') {
        renderCrossoversView(mainViewContainer);
    } else if (activeTab === 'mood-lab') {
        renderMoodLabView(mainViewContainer);
    } else if (activeTab === 'analytics') {
        renderAnalyticsView(mainViewContainer);
    } else if (activeTab === 'collections') {
        renderCollectionsView(mainViewContainer);
    }
}

// Boot application when DOM is ready
window.addEventListener('DOMContentLoaded', initApp);
