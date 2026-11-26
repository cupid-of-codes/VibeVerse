"""
Collection Service: Manages persistent saved collections of songs, cinema, and recommendations.
"""

import json
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from backend.models.entities import SavedCollection, utc_now


class CollectionService:
    @staticmethod
    def get_collections(db: Session, user_id: str = "default_user") -> List[Dict[str, Any]]:
        """Retrieve all items in the user's saved collection."""
        items = db.query(SavedCollection).filter(SavedCollection.user_id == user_id).order_by(SavedCollection.created_at.desc()).all()
        return [
            {
                "id": it.id,
                "item_id": it.item_id,
                "item_type": it.item_type,
                "title": it.title,
                "subtitle": it.subtitle,
                "language": it.language,
                "metadata": json.loads(it.metadata_json or "{}"),
                "created_at": it.created_at.isoformat() if it.created_at else ""
            }
            for it in items
        ]

    @staticmethod
    def add_to_collection(
        db: Session,
        item_id: str,
        item_type: str,
        title: str,
        subtitle: str = None,
        language: str = None,
        metadata: dict = None,
        user_id: str = "default_user"
    ) -> Dict[str, Any]:
        """Save an item to collection, avoiding duplicate entries."""
        existing = db.query(SavedCollection).filter(
            SavedCollection.user_id == user_id,
            SavedCollection.item_id == item_id,
            SavedCollection.item_type == item_type
        ).first()

        if existing:
            return {
                "id": existing.id,
                "item_id": existing.item_id,
                "item_type": existing.item_type,
                "title": existing.title,
                "subtitle": existing.subtitle,
                "language": existing.language,
                "metadata": json.loads(existing.metadata_json or "{}"),
                "created_at": existing.created_at.isoformat() if existing.created_at else ""
            }

        item = SavedCollection(
            user_id=user_id,
            item_id=item_id,
            item_type=item_type,
            title=title,
            subtitle=subtitle,
            language=language,
            metadata_json=json.dumps(metadata or {}, ensure_ascii=False),
            created_at=utc_now()
        )
        db.add(item)
        db.commit()
        db.refresh(item)

        return {
            "id": item.id,
            "item_id": item.item_id,
            "item_type": item.item_type,
            "title": item.title,
            "subtitle": item.subtitle,
            "language": item.language,
            "metadata": metadata or {},
            "created_at": item.created_at.isoformat()
        }

    @staticmethod
    def remove_from_collection(db: Session, item_id: str, item_type: str, user_id: str = "default_user") -> bool:
        """Remove item from collection."""
        deleted = db.query(SavedCollection).filter(
            SavedCollection.user_id == user_id,
            SavedCollection.item_id == item_id,
            SavedCollection.item_type == item_type
        ).delete()
        db.commit()
        return deleted > 0
