"""
AI-powered recommendation engine for assignment suggestions
"""

import openai
from typing import Dict, List, Any
import json
from core.config import settings

# Set OpenAI API key
openai.api_key = settings.OPENAI_API_KEY


class RecommendationEngine:
    """AI engine for generating assignment recommendations"""
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
    
    async def generate_recommendation(
        self, 
        prompt: str, 
        user_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate assignment recommendation based on prompt and user context"""
        
        # Build context-aware prompt
        system_prompt = self._build_system_prompt(user_context)
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1500
            )
            
            # Parse the AI response
            recommendation_text = response.choices[0].message.content
            
            # Extract structured data from the response
            recommendation = self._parse_recommendation(recommendation_text)
            
            # Enhance with additional resources
            recommendation["resources"] = await self._get_resources(
                recommendation["topic"]
            )
            
            return recommendation
            
        except Exception as e:
            # Fallback to a basic recommendation if AI fails
            return self._generate_fallback_recommendation(prompt)
    
    def _build_system_prompt(self, user_context: Dict[str, Any]) -> str:
        """Build system prompt with user context"""
        previous_assignments = user_context.get("previous_assignments", [])
        course_code = user_context.get("course_code", "")
        difficulty_preference = user_context.get("difficulty_preference", "")
        time_constraint = user_context.get("time_constraint", "")
        
        context_info = []
        if previous_assignments:
            context_info.append(f"Previous assignments: {', '.join(previous_assignments)}")
        if course_code:
            context_info.append(f"Course: {course_code}")
        if difficulty_preference:
            context_info.append(f"Difficulty preference: {difficulty_preference}")
        if time_constraint:
            context_info.append(f"Time constraint: {time_constraint} hours")
        
        context_str = "\n".join(context_info) if context_info else "No specific context provided"
        
        return f"""
You are an AI assistant that helps students find relevant and engaging assignment topics. 
Your goal is to suggest assignments that are educational, practical, and appropriate for the student's level.

Context about the student:
{context_str}

When suggesting an assignment, provide:
1. A clear, engaging topic title
2. A detailed description of what the assignment involves
3. Difficulty level (beginner, intermediate, advanced)
4. Estimated completion time in hours
5. A sample outline with 5-7 main sections/steps
6. Learning objectives (3-5 key skills/concepts they'll gain)

Make the assignment:
- Practical and hands-on
- Relevant to current industry practices
- Appropriate for the stated difficulty level
- Engaging and not overly complex
- Include both theoretical and practical components

Format your response as a JSON object with these exact keys:
- topic: string
- description: string  
- difficulty_level: string
- estimated_time: integer
- sample_outline: array of strings
- learning_objectives: array of strings
"""
    
    def _parse_recommendation(self, response_text: str) -> Dict[str, Any]:
        """Parse AI response into structured recommendation"""
        try:
            # Try to extract JSON from the response
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = response_text[start_idx:end_idx]
                return json.loads(json_str)
        except json.JSONDecodeError:
            pass
        
        # Fallback parsing if JSON extraction fails
        return self._parse_text_response(response_text)
    
    def _parse_text_response(self, response_text: str) -> Dict[str, Any]:
        """Parse text response when JSON parsing fails"""
        lines = response_text.split('\n')
        
        # Extract topic (usually in the first few lines)
        topic = "AI-Generated Assignment Topic"
        for line in lines[:5]:
            if line.strip() and not line.startswith('#'):
                topic = line.strip().replace('**', '').replace('#', '').strip()
                break
        
        return {
            "topic": topic,
            "description": response_text[:500] + "..." if len(response_text) > 500 else response_text,
            "difficulty_level": "intermediate",
            "estimated_time": 8,
            "sample_outline": [
                "Research and Planning",
                "Implementation Phase 1",
                "Implementation Phase 2", 
                "Testing and Validation",
                "Documentation",
                "Presentation Preparation"
            ],
            "learning_objectives": [
                "Understand core concepts",
                "Apply practical skills",
                "Develop problem-solving abilities"
            ]
        }
    
    def _generate_fallback_recommendation(self, prompt: str) -> Dict[str, Any]:
        """Generate a basic recommendation when AI fails"""
        return {
            "topic": f"Custom Assignment: {prompt[:50]}...",
            "description": f"An assignment based on your request: {prompt}",
            "difficulty_level": "intermediate",
            "estimated_time": 10,
            "sample_outline": [
                "Research and Analysis",
                "Design and Planning",
                "Implementation",
                "Testing and Debugging",
                "Documentation",
                "Final Review"
            ],
            "learning_objectives": [
                "Develop technical skills",
                "Improve problem-solving",
                "Enhance documentation abilities"
            ]
        }
    
    async def _get_resources(self, topic: str) -> List[Dict[str, str]]:
        """Get relevant resources for the topic"""
        # This would integrate with external APIs
        # For now, returning sample resources
        return [
            {
                "title": f"Tutorial: {topic}",
                "url": "https://example.com/tutorial",
                "type": "tutorial",
                "description": f"Comprehensive tutorial on {topic}"
            },
            {
                "title": f"Documentation: {topic}",
                "url": "https://example.com/docs",
                "type": "documentation", 
                "description": f"Official documentation for {topic}"
            },
            {
                "title": f"GitHub Repository: {topic}",
                "url": "https://github.com/example/repo",
                "type": "github",
                "description": f"Open source project related to {topic}"
            }
        ]
