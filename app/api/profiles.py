from flask import Blueprint, request, jsonify
from app import db
from app.models import BusinessProfile, PipelineRun, DiscoveredQuery, ContentRecommendation
import threading

profiles_bp = Blueprint('profiles', __name__)

@profiles_bp.route('/profiles', methods=['POST'])
def create_profile():
    """
    Register a new business profile
    ---
    tags:
      - Profiles
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            name:
              type: string
            domain:
              type: string
            industry:
              type: string
            description:
              type: string
            competitors:
              type: array
              items:
                type: string
    responses:
      201:
        description: Profile created
    """
    data = request.get_json()
    if not data or not 'name' in data or not 'domain' in data or not 'industry' in data:
        return jsonify({'error': 'Missing required fields'}), 400
        
    profile = BusinessProfile(
        name=data['name'],
        domain=data['domain'],
        industry=data['industry'],
        description=data.get('description', ''),
        competitors=data.get('competitors', [])
    )
    db.session.add(profile)
    db.session.commit()
    
    return jsonify({
        'profile_uuid': profile.uuid,
        'name': profile.name,
        'domain': profile.domain,
        'status': profile.status,
        'created_at': profile.created_at.isoformat()
    }), 201

@profiles_bp.route('/profiles/<profile_uuid>', methods=['GET'])
def get_profile(profile_uuid):
    """
    Retrieve a profile and its summary stats
    ---
    tags:
      - Profiles
    parameters:
      - name: profile_uuid
        in: path
        required: true
        type: string
    responses:
      200:
        description: Profile stats
      404:
        description: Profile not found
    """
    profile = BusinessProfile.query.get_or_404(profile_uuid)
    queries = DiscoveredQuery.query.filter_by(profile_uuid=profile_uuid).all()
    
    total_queries = len(queries)
    avg_score = sum(q.opportunity_score for q in queries if q.opportunity_score) / total_queries if total_queries > 0 else 0
    
    return jsonify({
        'profile_uuid': profile.uuid,
        'name': profile.name,
        'domain': profile.domain,
        'total_queries_discovered': total_queries,
        'avg_opportunity_score': round(avg_score, 2)
    }), 200

@profiles_bp.route('/profiles/<profile_uuid>/run', methods=['POST'])
def run_pipeline(profile_uuid):
    """
    Trigger the full 3-agent pipeline for a profile
    ---
    tags:
      - Pipeline
    parameters:
      - name: profile_uuid
        in: path
        required: true
        type: string
    responses:
      200:
        description: Pipeline run details and recommendations
      404:
        description: Profile not found
    """
    profile = BusinessProfile.query.get_or_404(profile_uuid)
    
    # We will invoke the pipeline service here
    from app.services.pipeline import run_pipeline_sync
    
    result = run_pipeline_sync(profile)
    
    return jsonify(result), 200

@profiles_bp.route('/profiles/<profile_uuid>/queries', methods=['GET'])
def get_queries(profile_uuid):
    """
    Return all discovered queries for a profile
    ---
    tags:
      - Queries
    parameters:
      - name: profile_uuid
        in: path
        required: true
        type: string
      - name: min_score
        in: query
        type: number
      - name: status
        in: query
        type: string
      - name: page
        in: query
        type: integer
      - name: per_page
        in: query
        type: integer
    responses:
      200:
        description: List of queries
    """
    profile = BusinessProfile.query.get_or_404(profile_uuid)
    
    min_score = request.args.get('min_score', type=float)
    status = request.args.get('status')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    query = DiscoveredQuery.query.filter_by(profile_uuid=profile_uuid)
    
    if min_score is not None:
        query = query.filter(DiscoveredQuery.opportunity_score >= min_score)
        
    if status:
        if status == 'visible':
            query = query.filter(DiscoveredQuery.domain_visible == True)
        elif status == 'not_visible':
            query = query.filter(DiscoveredQuery.domain_visible == False)
            
    queries = query.order_by(DiscoveredQuery.opportunity_score.desc().nullslast()).paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'items': [{
            'query_uuid': q.uuid,
            'query_text': q.query_text,
            'estimated_search_volume': q.estimated_search_volume,
            'competitive_difficulty': q.competitive_difficulty,
            'opportunity_score': q.opportunity_score,
            'domain_visible': q.domain_visible,
            'visibility_position': q.visibility_position,
            'discovered_at': q.discovered_at.isoformat()
        } for q in queries.items],
        'total': queries.total,
        'pages': queries.pages,
        'current_page': page
    }), 200

@profiles_bp.route('/profiles/<profile_uuid>/recommendations', methods=['GET'])
def get_recommendations(profile_uuid):
    """
    Return content recommendations generated by Agent 3
    ---
    tags:
      - Recommendations
    parameters:
      - name: profile_uuid
        in: path
        required: true
        type: string
    responses:
      200:
        description: List of recommendations
    """
    profile = BusinessProfile.query.get_or_404(profile_uuid)
    
    recommendations = ContentRecommendation.query.filter_by(profile_uuid=profile_uuid).all()
    
    return jsonify([{
        'recommendation_uuid': r.uuid,
        'target_query_uuid': r.query_uuid,
        'content_type': r.content_type,
        'title': r.title,
        'rationale': r.rationale,
        'target_keywords': r.target_keywords,
        'priority': r.priority
    } for r in recommendations]), 200
