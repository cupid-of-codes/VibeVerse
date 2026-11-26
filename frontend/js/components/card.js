/**
 * VibeVerse AI — Card Component Renderer
 * Renders cinematic entertainment and music cards with full reactivity and explainability.
 */

import { appState } from '../state.js';
import { api } from '../api.js';

export function renderCard(item, targetType = 'movie') {
    const isSong = (item.item_type === 'song' || targetType === 'song');
    const isFav = appState.isItemFavorite(item.id, isSong ? 'song' : item.item_type || targetType);
    const rating = appState.getItemRating(item.id, isSong ? 'song' : item.item_type || targetType) || 0;
    const isSaved = appState.isSavedInCollection(item.id, isSong ? 'song' : item.item_type || targetType);

    const typeLabel = isSong ? 'Song' : (item.item_type === 'series' ? 'Web Series' : 'Movie');
    const subtitle = item.director_or_artist || item.artist || item.director || (item.seasons ? `${item.seasons} Seasons` : '');
    const genres = (item.genres || []).slice(0, 3);
    const moods = (item.moods || item.mood_tags || []).slice(0, 2);

    const matchBadge = item.match_score 
        ? `<div class="cine-header-badge">${Math.round(item.match_score)}% Resonance</div>` 
        : '';

    const explanationHtml = item.explanation ? `
        <div class="cine-explain-box">
            <strong>Why:</strong> ${item.explanation.summary_text}
            ${item.explanation.shared_genres?.length ? `<div style="margin-top:4px; font-size:0.7rem; color:var(--accent-cyan)">• Shared Genres: ${item.explanation.shared_genres.join(', ')}</div>` : ''}
            ${item.explanation.matching_moods?.length ? `<div style="font-size:0.7rem; color:var(--accent-magenta)">• Mood Match: ${item.explanation.matching_moods.join(', ')}</div>` : ''}
        </div>
    ` : '';

    return `
        <div class="cine-card" data-id="${item.id}" data-type="${isSong ? 'song' : (item.item_type || targetType)}">
            ${matchBadge}
            <div class="cine-banner">
                <span class="cine-type-pill">${typeLabel} • ${item.language || 'Global'}</span>
            </div>
            <div class="cine-body">
                <div class="cine-title-row">
                    <div>
                        <div class="cine-title">${escapeHtml(item.title)}</div>
                        ${item.original_title && item.original_title !== item.title ? `<div class="cine-orig-title">${escapeHtml(item.original_title)}</div>` : ''}
                        <div class="cine-creator">${escapeHtml(subtitle)} ${item.year ? `(${item.year})` : ''}</div>
                    </div>
                </div>

                <div class="cine-tags-row">
                    ${genres.map(g => `<span class="tag-pill">${escapeHtml(g)}</span>`).join('')}
                    ${moods.map(m => `<span class="tag-pill mood-tag">${escapeHtml(m)}</span>`).join('')}
                </div>

                ${item.description ? `<p class="cine-desc">${escapeHtml(item.description)}</p>` : ''}
                ${explanationHtml}

                <div class="cine-actions-row">
                    <div class="rating-stars" data-id="${item.id}" data-type="${isSong ? 'song' : (item.item_type || targetType)}">
                        ${[1, 2, 3, 4, 5].map(starNum => `
                            <span class="star ${rating >= starNum ? 'active' : ''}" data-val="${starNum}">★</span>
                        `).join('')}
                    </div>

                    <div class="action-btn-group">
                        <button class="icon-btn btn-toggle-fav ${isFav ? 'active-favorite' : ''}" title="${isFav ? 'Remove from favorites' : 'Add to favorites'}">
                            ♥
                        </button>
                        <button class="icon-btn btn-toggle-save ${isSaved ? 'active-bookmark' : ''}" title="${isSaved ? 'Saved in library' : 'Save to collection'}">
                            ★
                        </button>
                    </div>
                </div>
            </div>
        </div>
    `;
}

function escapeHtml(str) {
    if (!str) return '';
    return str.replace(/[&<>'"]/g, tag => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        "'": '&#39;',
        '"': '&quot;'
    }[tag] || tag));
}

/**
 * Global card action handler binding
 */
export function bindCardActions(containerElement) {
    if (!containerElement) return;

    // Favorite button
    containerElement.querySelectorAll('.btn-toggle-fav').forEach(btn => {
        btn.onclick = async (e) => {
            e.stopPropagation();
            const card = btn.closest('.cine-card');
            const itemId = card.dataset.id;
            const itemType = card.dataset.type;
            const isFav = appState.isItemFavorite(itemId, itemType);

            try {
                if (isFav) {
                    await api.removePreferenceItem(itemId, itemType);
                } else {
                    await api.addPreferenceItem(itemId, itemType, 'favorite');
                }
            } catch (err) {
                console.error('Failed toggling favorite:', err);
            }
        };
    });

    // Star ratings
    containerElement.querySelectorAll('.rating-stars .star').forEach(star => {
        star.onclick = async (e) => {
            e.stopPropagation();
            const starsContainer = star.closest('.rating-stars');
            const itemId = starsContainer.dataset.id;
            const itemType = starsContainer.dataset.type;
            const ratingVal = parseFloat(star.dataset.val);

            try {
                await api.updateRating(itemId, itemType, ratingVal);
            } catch (err) {
                console.error('Failed updating rating:', err);
            }
        };
    });

    // Save to collection
    containerElement.querySelectorAll('.btn-toggle-save').forEach(btn => {
        btn.onclick = async (e) => {
            e.stopPropagation();
            const card = btn.closest('.cine-card');
            const itemId = card.dataset.id;
            const itemType = card.dataset.type;
            const isSaved = appState.isSavedInCollection(itemId, itemType);

            try {
                if (isSaved) {
                    await api.removeFromCollection(itemId, itemType);
                } else {
                    const title = card.querySelector('.cine-title')?.textContent || 'Saved Item';
                    const subtitle = card.querySelector('.cine-creator')?.textContent || '';
                    await api.saveToCollection({
                        id: itemId,
                        item_type: itemType,
                        title,
                        subtitle,
                        language: 'Global'
                    });
                }
            } catch (err) {
                console.error('Failed toggling collection:', err);
            }
        };
    });
}
