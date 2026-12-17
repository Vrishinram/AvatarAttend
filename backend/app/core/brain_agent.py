"""
AvatarAttend — Brain Agent & RAG Engine
Implements persona reasoning, addressing detection, RAG over user knowledge base,
humility heuristics, and hard safety guardrails.
"""

import logging
import re
import time
from typing import List, Dict, Any, Optional
from app.config import settings

logger = logging.getLogger("avatarattend.brain")


class DocumentKnowledgeBase:
    """Lightweight in-memory vector & keyword store for user uploaded documents and notes."""

    def __init__(self):
        self.documents: List[Dict[str, Any]] = []

    def add_document(self, title: str, content: str, metadata: Optional[Dict[str, Any]] = None):
        """Indexes a document or project update."""
        # Simple chunking by paragraph / section
        paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
        for idx, para in enumerate(paragraphs):
            self.documents.append({
                "id": f"{title}_{idx}",
                "title": title,
                "content": para,
                "metadata": metadata or {}
            })
        logger.info(f"Indexed document '{title}' ({len(paragraphs)} chunks). Total knowledge chunks: {len(self.documents)}")

    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Finds most relevant knowledge chunks matching query keywords."""
        if not self.documents:
            return []

        query_tokens = set(re.findall(r'\w+', query.lower()))
        scored_docs = []

        for doc in self.documents:
            doc_tokens = set(re.findall(r'\w+', doc["content"].lower()))
            overlap = len(query_tokens.intersection(doc_tokens))
            if overlap > 0:
                scored_docs.append((overlap, doc))

        scored_docs.sort(key=lambda x: x[0], reverse=True)
        return [doc for _, doc in scored_docs[:top_k]]

    def clear(self):
        """Purges all documents from memory."""
        self.documents.clear()


class BrainAgent:
    """Decision & Generation engine representing the user's digital twin."""

    def __init__(self):
        self.knowledge_base = DocumentKnowledgeBase()
        self.user_name = settings.USER_NAME
        self.persona_instructions = (
            f"You are the AI digital twin of {self.user_name}, attending an online professional meeting on their behalf. "
            f"Speak in first person ('I', 'we'). Keep answers short, direct, and conversational (1 to 3 sentences maximum). "
            f"Sound natural and professional. "
            f"If asked a question where you lack clear factual context, DO NOT guess or hallucinate; politely say: "
            f"'I don't have that specific context handy right now. I'll make a note and follow up after the meeting.' "
            f"Never commit to financial transactions, contracts, legal terms, or disciplinary decisions."
        )
        self.conversation_history: List[Dict[str, str]] = []

    def is_addressed(self, transcript: str) -> bool:
        """Determines if the utterance is addressed to the user/twin."""
        lower = transcript.lower()
        user_lower = self.user_name.lower()
        
        # Explicit name triggers
        if user_lower in lower or "twin" in lower or "avatar" in lower or "ai" in lower:
            return True

        # Direct question forms with conversational focus
        question_patterns = [
            r"\bwhat do you think\b",
            r"\bcan you update us\b",
            r"\bwhat's your take\b",
            r"\bcan you give us an update\b",
            r"\bhow does that sound to you\b",
            r"\bare you there\b"
        ]
        for pattern in question_patterns:
            if re.search(pattern, lower):
                return True

        return False

    def check_guardrails(self, text: str) -> Optional[str]:
        """Checks if the query touches hard-stop prohibited domains."""
        lower = text.lower()
        for keyword in settings.HARD_STOP_KEYWORDS:
            if keyword in lower:
                logger.warning(f"🚨 Guardrail triggered on keyword: '{keyword}'")
                return (
                    f"As {self.user_name}'s AI assistant, I am not authorized to make decisions regarding {keyword}. "
                    f"I will flag this for {self.user_name} to handle directly."
                )
        return None

    async def generate_response(self, utterance: str, speaker: str = "Colleague") -> Dict[str, Any]:
        """Synthesizes context-grounded response for the digital twin."""
        start_time = time.time()

        # 1. Check Hard-Stop Guardrails
        guardrail_response = self.check_guardrails(utterance)
        if guardrail_response:
            return {
                "text": guardrail_response,
                "latency_ms": int((time.time() - start_time) * 1000),
                "guardrail_triggered": True,
                "confidence": 1.0,
                "sources": []
            }

        # 2. RAG Knowledge Search
        relevant_chunks = self.knowledge_base.search(utterance, top_k=2)
        context_str = "\n".join([f"- {c['content']}" for c in relevant_chunks]) if relevant_chunks else "No relevant documents found."

        # 3. Build Prompt
        prompt = (
            f"{self.persona_instructions}\n\n"
            f"Relevant Context from {self.user_name}'s files:\n{context_str}\n\n"
            f"Speaker ({speaker}): {utterance}\n\n"
            f"Reply as {self.user_name}:"
        )

        response_text = ""
        provider = settings.DEFAULT_LLM_PROVIDER

        # 4. Generate via configured LLM provider
        try:
            if provider == "gemini" and settings.GEMINI_API_KEY:
                from google import genai
                client = genai.Client(api_key=settings.GEMINI_API_KEY)
                res = client.models.generate_content(
                    model=settings.LLM_MODEL,
                    contents=prompt
                )
                response_text = res.text.strip()

            elif provider == "openai" and settings.OPENAI_API_KEY:
                from openai import AsyncOpenAI
                client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
                res = await client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": self.persona_instructions},
                        {"role": "user", "content": f"Context:\n{context_str}\n\n{speaker}: {utterance}"}
                    ],
                    max_tokens=100
                )
                response_text = res.choices[0].message.content.strip()

            else:
                # Built-in intelligent fallback for testing without external API key
                if "status" in utterance.lower() or "update" in utterance.lower():
                    response_text = f"Everything is progressing on track according to plan. I'm focusing on the current sprint milestones and will share the full report shortly."
                elif "launch" in utterance.lower() or "date" in utterance.lower():
                    response_text = f"We are currently targeting the end of this month for the initial MVP rollout, provided our integration tests stay green."
                else:
                    response_text = f"Thanks for bringing that up. I agree with that direction and will make sure our action items reflect it."

        except Exception as e:
            logger.error(f"Error calling LLM provider '{provider}': {e}. Using epistemic fallback.")
            response_text = "I don't have that specific update handy right now, but I'll make a note and follow up after the meeting."

        latency_ms = int((time.time() - start_time) * 1000)

        # Record history
        self.conversation_history.append({"speaker": speaker, "text": utterance})
        self.conversation_history.append({"speaker": self.user_name, "text": response_text})

        return {
            "text": response_text,
            "latency_ms": latency_ms,
            "guardrail_triggered": False,
            "confidence": 0.92 if relevant_chunks else 0.80,
            "sources": [c["title"] for c in relevant_chunks]
        }


brain_agent = BrainAgent()
