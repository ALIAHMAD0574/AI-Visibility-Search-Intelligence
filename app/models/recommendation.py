import uuid
from datetime import datetime, timezone
from app import db

class ContentRecommendation(db.Model):
    __tablename__ = 'content_recommendations'
    
    uuid = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    profile_uuid = db.Column(db.String(36), db.ForeignKey('business_profiles.uuid'), nullable=False)
    query_uuid = db.Column(db.String(36), db.ForeignKey('discovered_queries.uuid'), nullable=False)
    content_type = db.Column(db.String(100), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    rationale = db.Column(db.Text, nullable=False)
    target_keywords = db.Column(db.JSON, nullable=False)
    priority = db.Column(db.String(50), default='medium')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
