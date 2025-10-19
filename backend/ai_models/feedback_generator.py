"""
AI-powered feedback generator for assignments
"""

import openai
from typing import Dict, List, Any, Optional
import json
from core.config import settings

# Set OpenAI API key
openai.api_key = settings.OPENAI_API_KEY


class FeedbackGenerator:
    """AI engine for generating assignment feedback"""
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
    
    async def generate_feedback(
        self,
        content: str,
        feedback_type: str,
        assignment_context: Dict[str, Any],
        specific_areas: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Generate AI feedback on assignment content"""
        
        system_prompt = self._build_feedback_prompt(feedback_type, assignment_context, specific_areas)
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": content}
                ],
                temperature=0.3,  # Lower temperature for more consistent feedback
                max_tokens=2000
            )
            
            feedback_text = response.choices[0].message.content
            feedback = self._parse_feedback(feedback_text, feedback_type)
            
            return feedback
            
        except Exception as e:
            return self._generate_fallback_feedback(content, feedback_type)
    
    def _build_feedback_prompt(
        self, 
        feedback_type: str, 
        assignment_context: Dict[str, Any],
        specific_areas: Optional[List[str]] = None
    ) -> str:
        """Build system prompt for feedback generation"""
        
        topic = assignment_context.get("topic", "assignment")
        difficulty = assignment_context.get("difficulty_level", "intermediate")
        course = assignment_context.get("course", "course")
        
        focus_areas = ""
        if specific_areas:
            focus_areas = f"\nFocus specifically on: {', '.join(specific_areas)}"
        
        if feedback_type == "code":
            return f"""
You are an expert code reviewer and programming instructor. Analyze the provided code and give constructive feedback.

Assignment Context:
- Topic: {topic}
- Course: {course}
- Difficulty Level: {difficulty}
{focus_areas}

Provide feedback on:
1. Code Quality (readability, structure, best practices)
2. Functionality (correctness, efficiency, edge cases)
3. Documentation (comments, docstrings, clarity)
4. Performance (optimization opportunities)
5. Security (potential vulnerabilities)

Format your response as JSON with these keys:
- overall_score: float (0-100)
- strengths: array of strings
- areas_for_improvement: array of strings
- detailed_feedback: object with categories as keys
- suggestions: array of specific improvement suggestions
- resources: array of helpful resources

Be constructive, specific, and educational in your feedback.
"""
        
        elif feedback_type == "essay":
            return f"""
You are an expert academic writing instructor. Analyze the provided essay and give constructive feedback.

Assignment Context:
- Topic: {topic}
- Course: {course}
- Difficulty Level: {difficulty}
{focus_areas}

Provide feedback on:
1. Content Quality (accuracy, depth, relevance)
2. Structure and Organization (flow, logical progression)
3. Writing Style (clarity, conciseness, tone)
4. Grammar and Mechanics (syntax, punctuation, spelling)
5. Citations and References (if applicable)

Format your response as JSON with these keys:
- overall_score: float (0-100)
- strengths: array of strings
- areas_for_improvement: array of strings
- detailed_feedback: object with categories as keys
- suggestions: array of specific improvement suggestions
- resources: array of helpful resources

Be constructive, specific, and educational in your feedback.
"""
        
        else:  # general/document
            return f"""
You are an expert academic advisor. Analyze the provided assignment content and give constructive feedback.

Assignment Context:
- Topic: {topic}
- Course: {course}
- Difficulty Level: {difficulty}
{focus_areas}

Provide feedback on:
1. Content Quality (completeness, accuracy, depth)
2. Organization and Structure (logical flow, clarity)
3. Presentation (formatting, readability)
4. Understanding (demonstration of knowledge)
5. Originality and Critical Thinking

Format your response as JSON with these keys:
- overall_score: float (0-100)
- strengths: array of strings
- areas_for_improvement: array of strings
- detailed_feedback: object with categories as keys
- suggestions: array of specific improvement suggestions
- resources: array of helpful resources

Be constructive, specific, and educational in your feedback.
"""
    
    def _parse_feedback(self, response_text: str, feedback_type: str) -> Dict[str, Any]:
        """Parse AI response into structured feedback"""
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
        return self._parse_text_feedback(response_text, feedback_type)
    
    def _parse_text_feedback(self, response_text: str, feedback_type: str) -> Dict[str, Any]:
        """Parse text response when JSON parsing fails"""
        lines = response_text.split('\n')
        
        # Extract score if mentioned
        score = 75.0  # Default score
        for line in lines:
            if 'score' in line.lower() and any(char.isdigit() for char in line):
                try:
                    score = float(''.join(filter(lambda x: x.isdigit() or x == '.', line)))
                    break
                except ValueError:
                    pass
        
        return {
            "overall_score": score,
            "strengths": [
                "Good understanding of the topic",
                "Clear presentation of ideas",
                "Appropriate level of detail"
            ],
            "areas_for_improvement": [
                "Could benefit from more examples",
                "Consider improving organization",
                "Add more critical analysis"
            ],
            "detailed_feedback": {
                "content": response_text[:300] + "..." if len(response_text) > 300 else response_text,
                "structure": "Well-organized overall",
                "clarity": "Generally clear and understandable"
            },
            "suggestions": [
                "Add more specific examples",
                "Improve transitions between sections",
                "Consider peer review"
            ],
            "resources": [
                "Writing style guide",
                "Academic writing resources",
                "Subject-specific references"
            ]
        }
    
    def _generate_fallback_feedback(self, content: str, feedback_type: str) -> Dict[str, Any]:
        """Generate basic feedback when AI fails"""
        return {
            "overall_score": 70.0,
            "strengths": [
                "Content addresses the topic",
                "Shows effort and engagement"
            ],
            "areas_for_improvement": [
                "Could use more detail",
                "Consider improving structure"
            ],
            "detailed_feedback": {
                "general": "The content shows understanding of the topic but could be enhanced with more detail and better organization."
            },
            "suggestions": [
                "Add more specific examples",
                "Improve organization and flow",
                "Consider additional research"
            ],
            "resources": [
                "Academic writing guide",
                "Subject-specific resources"
            ]
        }
