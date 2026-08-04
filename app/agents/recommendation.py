from app.agents.base import BaseAgent
import json

class ContentRecommendationAgent(BaseAgent):
    def generate_recommendations(self, profile, top_queries):
        if not top_queries:
            return []
            
        system_prompt = """
        You are an expert SEO and content strategist.
        Given a list of queries where a brand is currently NOT visible in AI answers, generate specific, actionable content recommendations.
        For each query, provide one strong, unique content recommendation.
        
        CRITICAL RULES:
        1. Ensure all `target_keywords` are highly relevant, distinct, and NOT redundant. Do not repeat the same keyword.
        2. Provide diverse `title` formats. Avoid starting every title with "The Ultimate Guide".
        3. Make the `rationale` specific to the query and the business.
        
        Output MUST be valid JSON in this exact schema:
        {
            "recommendations": [
                {
                    "query_uuid": "uuid-from-input",
                    "content_type": "blog_post | landing_page | faq | comparison_guide",
                    "title": "Suggested Title",
                    "rationale": "Specific reason why this addresses the gap",
                    "target_keywords": ["keyword1", "keyword2", "keyword3"],
                    "priority": "high | medium | low"
                }
            ]
        }
        """
        
        queries_data = [{"query_uuid": q['uuid'], "query_text": q['text']} for q in top_queries]
        
        user_prompt = f"""
        Business Name: {profile.name}
        Domain: {profile.domain}
        
        Queries to address:
        {json.dumps(queries_data, indent=2)}
        """
        
        mock_response = {
            "recommendations": [
                {
                    "query_uuid": q['uuid'],
                    "content_type": "comparison_guide" if "vs" in q['text'].lower() else "blog_post",
                    "title": f"Strategic Guide: {' '.join(q['text'].split()[:6])}...",
                    "rationale": f"Targets the specific gap for '{q['text']}' by offering a direct, expert answer.",
                    "target_keywords": list(set([q['text'].split()[0].lower(), profile.name.lower(), "ai strategy"])),
                    "priority": "high"
                } for q in top_queries
            ]
        }
        
        result = self.call_llm_json(system_prompt, user_prompt, mock_response)
        
        return result.get('recommendations', [])
