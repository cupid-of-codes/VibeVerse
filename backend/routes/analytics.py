"""
Analytics, Search, Collections, and Catalog Routers for VibeVerse AI.
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.entities import MusicItem, EntertainmentItem
from backend.services.profile_service import ProfileService
from backend.services.search_service import SearchService
from backend.services.collection_service import CollectionService
from backend.schemas.api_schemas import (
    CollectionItemCreate,
    CollectionItemResponse
)

# 1. Analytics Router
analytics_router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@analytics_router.get("")
def get_analytics(db: Session = Depends(get_db)):
    """Fetch current dynamic analytics for Chart.js."""
    profile_data, _ = ProfileService.get_or_calculate_profile(db)
    return {
        "preference_version": profile_data["preference_version"],
        "analytics": profile_data["analytics"]
    }


# 2. Search Router
search_router = APIRouter(prefix="/api/search", tags=["Search"])


@search_router.get("")
def search_items(
    q: str = Query("", description="Search term in English or Hindi"),
    category: str = Query("all", description="'all', 'songs', 'movies', or 'series'"),
    language: str = Query("All Languages", description="'All Languages', 'English', or 'Hindi'"),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """Unified search across songs, movies, series, genres, and moods."""
    return SearchService.search(
        db=db,
        query=q,
        category=category,
        language=language,
        limit=limit
    )


# 3. Collections Router
collections_router = APIRouter(prefix="/api/collections", tags=["Collections"])


@collections_router.get("", response_model=List[CollectionItemResponse])
def get_collections(db: Session = Depends(get_db)):
    """Fetch all saved items in the user's collection."""
    return CollectionService.get_collections(db)


@collections_router.post("", response_model=CollectionItemResponse)
def add_to_collection(payload: CollectionItemCreate, db: Session = Depends(get_db)):
    """Save an item to persistent collection."""
    return CollectionService.add_to_collection(
        db=db,
        item_id=payload.item_id,
        item_type=payload.item_type,
        title=payload.title,
        subtitle=payload.subtitle,
        language=payload.language,
        metadata=payload.metadata
    )


@collections_router.delete("/{item_id}")
def remove_from_collection(
    item_id: str,
    item_type: str = Query(..., description="'song', 'movie', 'series', or 'recommendation'"),
    db: Session = Depends(get_db)
):
    """Remove item from collection."""
    success = CollectionService.remove_from_collection(db, item_id, item_type)
    return {"success": success}


# 4. Catalog Router
catalog_router = APIRouter(prefix="/api/catalog", tags=["Catalog"])


@catalog_router.get("/songs")
def get_all_songs(
    language: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Browse catalog songs."""
    query = db.query(MusicItem)
    if language and language != "All Languages":
        query = query.filter(MusicItem.language == language)
    songs = query.all()
    return [
        {
            "id": s.id,
            "title": s.title,
            "original_title": s.original_title,
            "artist": s.artist,
            "album": s.album,
            "language": s.language,
            "year": s.year,
            "genres": s.genres,
            "mood_tags": s.mood_tags,
            "audio_features": s.audio_features,
            "description": s.description
        }
        for s in songs
    ]


@catalog_router.get("/cinema")
def get_all_cinema(
    item_type: Optional[str] = Query(None, description="'movie' or 'series'"),
    language: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Browse catalog movies and series."""
    query = db.query(EntertainmentItem)
    if item_type:
        query = query.filter(EntertainmentItem.item_type == item_type)
    if language and language != "All Languages":
        query = query.filter(EntertainmentItem.language == language)
    items = query.all()
    return [
        {
            "id": it.id,
            "item_type": it.item_type,
            "title": it.title,
            "original_title": it.original_title,
            "director": it.director,
            "language": it.language,
            "year": it.year,
            "seasons": it.seasons,
            "rating": it.rating,
            "genres": it.genres,
            "mood_profile": it.mood_profile,
            "themes": it.themes,
            "description": it.description
        }
        for it in items
    ]
