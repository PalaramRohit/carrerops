import google.generativeai as genai
import os
import json
import logging
import httpx
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class InterviewService:
    def __init__(self):
        # Configure Gemini API (Primary / Frontend)
        self.gemini_key = os.getenv("GEMINI_API_KEY")
        if not self.gemini_key:
             logger.warning("GEMINI_API_KEY not set. Frontend generation will fail or mock.")
        else:
            genai.configure(api_key=self.gemini_key)
            model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
            self.model = genai.GenerativeModel(model_name)

        # Configure GPT-OSS (Behavioral)
        self.gpt_oss_endpoint = os.getenv("GPT_OSS_ENDPOINT")
        
        # Configure Technical Evaluator
        self.ollama_endpoint = os.getenv("OLLAMA_ENDPOINT")

    async def _call_gemini(self, prompt: str) -> str:
        """Helper to call Gemini API (Async)"""
        if not self.gemini_key:
            return "{}"
        try:
            # Note: google-generativeai supports async
            response = await self.model.generate_content_async(prompt)
            return response.text
        except Exception as e:
            logger.error(f"Error calling Gemini: {e}")
            return "{}"

    async def _call_gpt_oss(self, prompt: str) -> str:
        """
        Calls the GPT-OSS / OpenAI-Compatible Endpoint (Async).
        """
        if not self.gpt_oss_endpoint:
            if self.gemini_key:
                return await self._call_gemini(prompt)
            return json.dumps({
                "clarity": 8, "structure": 7, "confidence": 8,
                "star": {"situation": 1, "task": 1, "action": 1, "result": 1},
                "summary": "Mock Behavioral Evaluation (No Endpoint Configured)"
            })

        try:
            headers = {"Content-Type": "application/json"}
            gpt_oss_key = os.getenv("GPT_OSS_API_KEY")
            if gpt_oss_key:
                headers["Authorization"] = f"Bearer {gpt_oss_key}"

            payload = {
                "model": os.getenv("GPT_OSS_MODEL", "gpt-3.5-turbo"),
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(self.gpt_oss_endpoint, json=payload, headers=headers, timeout=30.0)
                response.raise_for_status()
                data = response.json()
            
            if "choices" in data and len(data["choices"]) > 0:
                return data["choices"][0]["message"]["content"]
            return "{}"
            
        except Exception as e:
            logger.error(f"Error calling GPT-OSS: {e}")
            return "{}"

    async def _call_ollama(self, prompt: str) -> str:
        """
        Calls Technical Evaluator Endpoint (Async).
        """
        if not self.ollama_endpoint:
            if self.gemini_key:
                return await self._call_gemini(prompt)
            return json.dumps({
                "technical_accuracy": 9, "depth_of_understanding": 8, "explanation_quality": 8,
                "remarks": "Mock Technical Evaluation (No Endpoint Configured)"
            })
            
        try:
            headers = {"Content-Type": "application/json"}
            ollama_key = os.getenv("OLLAMA_API_KEY")
            if ollama_key:
                headers["Authorization"] = f"Bearer {ollama_key}"
            
            payload = {
                "model": os.getenv("OLLAMA_MODEL", "llama-3.3-70b"), 
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.1
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(self.ollama_endpoint, json=payload, headers=headers, timeout=60.0)
                response.raise_for_status()
                data = response.json()
            
            if "choices" in data and len(data["choices"]) > 0:
                return data["choices"][0]["message"]["content"]
            return data.get("response", "{}")
            
        except Exception as e:
            logger.error(f"Error calling Technical Evaluator: {e}")
            return "{}"

    async def evaluate_behavioral(self, system_prompt: str, task_prompt: str, user_input: str) -> Dict[str, Any]:
        """Uses 'GPT-OSS' to evaluate behavior."""
        full_prompt = f"{system_prompt}\n\nTASK:\n{task_prompt}\n\nCANDIDATE INPUT:\n{user_input}\n\nJSON ONLY."
        response_text = await self._call_gpt_oss(full_prompt)
        return self._parse_json(response_text)

    async def evaluate_technical(self, system_prompt: str, task_prompt: str, user_input: str) -> Dict[str, Any]:
        """Uses 'Technical Evaluator' to evaluate technical depth."""
        full_prompt = f"{system_prompt}\n\nTASK:\n{task_prompt}\n\nCANDIDATE INPUT:\n{user_input}\n\nJSON ONLY."
        response_text = await self._call_ollama(full_prompt)
        return self._parse_json(response_text)

    async def generate_interviewer_response(self, system_prompt: str, instruction: str, context: str) -> str:
        """Uses 'Gemini' for the Frontend Persona."""
        full_prompt = f"{system_prompt}\n\nINSTRUCTION:\n{instruction}\n\nCONTEXT:\n{context}\n"
        response_text = await self._call_gemini(full_prompt)
        return response_text.strip()

    def _parse_json(self, text: str) -> Dict[str, Any]:
        try:
            clean_json = text.replace("```json", "").replace("```", "").strip()
            return json.loads(clean_json)
        except json.JSONDecodeError:
            logger.error(f"Failed to parse JSON: {text}")
            return {}
