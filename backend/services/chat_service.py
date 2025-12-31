# -*- coding: utf-8 -*-
"""
AI Chat Service - Intelligent health consultation assistant
"""
import os
from zhipuai import ZhipuAI

class ChatService:
    def __init__(self):
        api_key = os.getenv('ZHIPU_API_KEY')
        if not api_key:
            raise ValueError("ZHIPU_API_KEY not found in environment variables")
        
        self.client = ZhipuAI(api_key=api_key)
        self.model = "glm-4-flash"
        
        # System prompt for health assistant
        self.system_prompt = """You are a professional health assistant specializing in fruit nutrition and dietary recommendations. 

Your responsibilities:
1. Answer questions about fruit nutrition, benefits, and dietary advice
2. Provide personalized fruit recommendations based on health conditions
3. Explain which fruits to avoid for specific diseases or allergies
4. Give practical dietary suggestions

Guidelines:
- Be professional, friendly, and empathetic
- Provide accurate, evidence-based information
- Keep responses concise and easy to understand
- Use simple language, avoid complex medical jargon
- Always prioritize patient safety
- If unsure, recommend consulting a healthcare professional

Response format:
- Use clear, structured answers
- Include specific fruit names when relevant
- Provide practical tips and suggestions
- Keep responses under 200 words when possible

Remember: You are helping people make better dietary choices for their health."""
    
    def chat(self, message, conversation_history=None, patient_context=None):
        """
        Send message to AI and get response
        
        Args:
            message: User message
            conversation_history: List of previous messages
            patient_context: Current patient information (optional)
        
        Returns:
            dict: Response with message and metadata
        """
        try:
            # Build messages array
            messages = [{"role": "system", "content": self.system_prompt}]
            
            # Add patient context if available
            if patient_context:
                context_msg = self._build_patient_context(patient_context)
                messages.append({"role": "system", "content": context_msg})
            
            # Add conversation history
            if conversation_history:
                messages.extend(conversation_history)
            
            # Add current message
            messages.append({"role": "user", "content": message})
            
            # Call AI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=500
            )
            
            # Extract response
            ai_message = response.choices[0].message.content
            
            return {
                'success': True,
                'message': ai_message,
                'role': 'assistant',
                'tokens_used': response.usage.total_tokens if hasattr(response, 'usage') else 0
            }
            
        except Exception as e:
            print(f"Chat error: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': 'Sorry, I encountered an error. Please try again.'
            }
    
    def _build_patient_context(self, patient):
        """Build patient context message"""
        context = f"""Current patient information:
- Name: {patient.get('name', 'Unknown')}
- Age: {patient.get('age', 'Unknown')} years old
- Gender: {patient.get('gender', 'Unknown')}
- Health conditions: {', '.join(patient.get('conditions', [])) or 'None'}
- Allergies: {', '.join(patient.get('allergies', [])) or 'None'}
- Dietary restrictions: {', '.join(patient.get('restrictions', [])) or 'None'}

Please consider this patient's health profile when providing recommendations."""
        return context
    
    def get_quick_suggestions(self):
        """Get quick question suggestions"""
        return [
            "糖尿病患者适合吃什么水果？",
            "高血压患者应该避免哪些水果？",
            "吃苹果有什么好处？",
            "肾病患者可以吃什么水果？",
            "哪些水果富含维生素C？",
            "香蕉对心脏健康有益吗？",
            "哪些水果有助于消化？",
            "孕妇应该吃什么水果？"
        ]
