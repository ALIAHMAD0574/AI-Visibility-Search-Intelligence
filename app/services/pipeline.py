from app import db
from app.models import PipelineRun, DiscoveredQuery, ContentRecommendation
from app.agents.discovery import QueryDiscoveryAgent
from app.agents.scoring import VisibilityScoringAgent
from app.agents.recommendation import ContentRecommendationAgent
from app.utils.scoring import calculate_opportunity_score
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_pipeline_sync(profile):
    run = PipelineRun(profile_uuid=profile.uuid, status='running')
    db.session.add(run)
    db.session.commit()
    
    try:
        # Agent 1: Discovery
        discovery_agent = QueryDiscoveryAgent()
        discovered = discovery_agent.discover_queries(profile)
        
        if not discovered:
            run.status = 'failed'
            run.error_message = 'Agent 1 returned no queries.'
            db.session.commit()
            return {'error': run.error_message}
            
        run.queries_discovered = len(discovered)
        
        # Agent 2: Scoring
        scoring_agent = VisibilityScoringAgent()
        
        query_objects = []
        for q_text in discovered:
            score_data = scoring_agent.score_query(q_text, profile.domain)
            
            if score_data:
                opp_score = calculate_opportunity_score(
                    score_data.get('volume', 0),
                    score_data.get('difficulty', 50),
                    score_data.get('domain_visible', False)
                )
                
                query_obj = DiscoveredQuery(
                    profile_uuid=profile.uuid,
                    run_uuid=run.uuid,
                    query_text=q_text,
                    estimated_search_volume=score_data.get('volume'),
                    competitive_difficulty=score_data.get('difficulty'),
                    domain_visible=score_data.get('domain_visible'),
                    visibility_position=score_data.get('visibility_position'),
                    opportunity_score=opp_score
                )
                db.session.add(query_obj)
                query_objects.append(query_obj)
                run.queries_scored += 1
                
        db.session.commit() # Save queries
        
        # Identify top scoring invisible queries
        top_queries = sorted([q for q in query_objects if not q.domain_visible], 
                             key=lambda x: (x.opportunity_score or 0), reverse=True)[:5]
                             
        top_query_dicts = [{'uuid': q.uuid, 'text': q.query_text, 'score': q.opportunity_score} for q in top_queries]
        
        # Agent 3: Recommendation
        recommendation_agent = ContentRecommendationAgent()
        recs = recommendation_agent.generate_recommendations(profile, top_query_dicts)
        
        for rec in recs:
            rec_obj = ContentRecommendation(
                profile_uuid=profile.uuid,
                query_uuid=rec['query_uuid'],
                content_type=rec['content_type'],
                title=rec['title'],
                rationale=rec['rationale'],
                target_keywords=rec.get('target_keywords', []),
                priority=rec.get('priority', 'medium')
            )
            db.session.add(rec_obj)
            
        run.status = 'completed'
        from datetime import datetime, timezone
        run.completed_at = datetime.now(timezone.utc)
        db.session.commit()
        
        # Build response
        return {
            'run_uuid': run.uuid,
            'status': run.status,
            'queries_discovered': run.queries_discovered,
            'queries_scored': run.queries_scored,
            'top_opportunity_queries': [
                {'query_text': q.query_text, 'opportunity_score': q.opportunity_score} 
                for q in sorted(query_objects, key=lambda x: (x.opportunity_score or 0), reverse=True)[:3]
            ],
            'recommendations': [
                {
                    'title': r['title'], 
                    'content_type': r['content_type'],
                    'priority': r.get('priority', 'medium')
                } for r in recs
            ]
        }
        
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        run.status = 'failed'
        run.error_message = str(e)
        db.session.commit()
        return {'error': str(e), 'status': 'failed'}
