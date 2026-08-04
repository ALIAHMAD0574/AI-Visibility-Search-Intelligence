import uuid
from datetime import datetime, timezone
from app import db

class BusinessProfile(db.Model):
    __tablename__ = 'business_profiles'
    
    uuid = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(100), nullable=False)
    domain = db.Column(db.String(100), nullable=False)
    industry = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    competitors = db.Column(db.JSON, nullable=True)
    status = db.Column(db.String(50), default='created')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    pipeline_runs = db.relationship('PipelineRun', backref='profile', lazy=True)
    discovered_queries = db.relationship('DiscoveredQuery', backref='profile', lazy=True)
    recommendations = db.relationship('ContentRecommendation', backref='profile', lazy=True)
