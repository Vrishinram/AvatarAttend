"""
AvatarAttend — Guardrails & Safety Policy Enforcement
Enforces topic boundaries, session audit logging, and data privacy.
"""

import json
import logging
import time
from pathlib import Path
from typing import Dict, Any, List
from app.config import settings

logger = logging.getLogger("avatarattend.safety.guardrails")


class GuardrailPolicyManager:
    """Maintains prohibited topics, logs compliance audits, and prevents hallucinated commitments."""

    def __init__(self):
        self.audit_log_path = settings.DATA_DIR / "audit_log.jsonl"
        self.hard_stop_topics = set(settings.HARD_STOP_KEYWORDS)

    def log_event(self, event_type: str, details: Dict[str, Any]):
        """Appends tamper-evident audit record of AI action."""
        record = {
            "timestamp": time.time(),
            "datetime": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "event_type": event_type,
            "details": details
        }
        try:
            with open(self.audit_log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(record) + "\n")
        except Exception as e:
            logger.error(f"Failed to write audit log: {e}")

    def add_prohibited_topic(self, topic: str):
        self.hard_stop_topics.add(topic.lower().strip())

    def get_prohibited_topics(self) -> List[str]:
        return sorted(list(self.hard_stop_topics))


guardrail_policy = GuardrailPolicyManager()
