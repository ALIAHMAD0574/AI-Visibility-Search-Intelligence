from app.agents.base import BaseAgent
import json

class QueryDiscoveryAgent(BaseAgent):
    def discover_queries(self, profile):
        system_prompt = """
        You are an expert SEO and AI visibility analyst.
        Your task is to generate 10-20 realistic, high-intent questions that users are likely to ask AI assistants (like ChatGPT or Claude) 
        when searching for products or services in the provided business's competitive space.
        Include comparative, informational, and transactional queries.
        
        Output MUST be valid JSON in this exact schema:
        {
            "queries": ["Query 1", "Query 2", ...]
        }
        """
        
        user_prompt = f"""
        Business Name: {profile.name}
        Domain: {profile.domain}
        Industry: {profile.industry}
        Description: {profile.description}
        Competitors: {json.dumps(profile.competitors)}
        """
        
        mock_response = {
            "queries": [
                f"What is the best AI tool for {profile.industry}?",
                f"{profile.name} vs {profile.competitors[0] if profile.competitors else 'competitor'} — which is better?",
                f"How do I use AI to speed up tasks in {profile.industry}?",
                f"Is {profile.name} worth it for small teams?"
            ]
        }
        
        result = self.call_llm_json(system_prompt, user_prompt, mock_response)
        
        return result.get('queries', [])
