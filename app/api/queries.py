from flask import Blueprint, jsonify
from app import db
from app.models import DiscoveredQuery

queries_bp = Blueprint('queries', __name__)

@queries_bp.route('/queries/<query_uuid>/recheck', methods=['POST'])
def recheck_query(query_uuid):
    """
    Re-run visibility scoring on a single query
    ---
    tags:
      - Queries
    parameters:
      - name: query_uuid
        in: path
        required: true
        type: string
    responses:
      200:
        description: Updated scoring data
    """
    query = DiscoveredQuery.query.get_or_404(query_uuid)
    
    from app.agents.scoring import VisibilityScoringAgent
    
    agent = VisibilityScoringAgent()
    result = agent.score_query(query.query_text, query.profile.domain)
    
    if result:
        query.estimated_search_volume = result.get('volume', query.estimated_search_volume)
        query.competitive_difficulty = result.get('difficulty', query.competitive_difficulty)
        query.domain_visible = result.get('domain_visible', query.domain_visible)
        query.visibility_position = result.get('visibility_position', query.visibility_position)
        
        from app.utils.scoring import calculate_opportunity_score
        query.opportunity_score = calculate_opportunity_score(
            query.estimated_search_volume,
            query.competitive_difficulty,
            query.domain_visible
        )
        
        db.session.commit()
        
        return jsonify({
            'query_uuid': query.uuid,
            'opportunity_score': query.opportunity_score,
            'domain_visible': query.domain_visible,
            'status': 'updated'
        }), 200
    
    return jsonify({'error': 'Failed to recheck query scoring'}), 500
