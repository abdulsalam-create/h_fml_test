import logging
import json
from typing import Dict, Any, List
from app.core.config import settings

logger = logging.getLogger("bugbounty.analyzer")

class RuleEngine:
    def evaluate(self, finding: Dict[str, Any]) -> Dict[str, Any]:
        """Apply basic deterministic rules."""
        # E.g., downgrade severity for common false positives
        title = finding.get("title", "").lower()
        if "out of date" in title and finding.get("severity") in ["high", "critical"]:
            logger.info(f"RuleEngine: Downgrading severity for {title}")
            finding["severity"] = "medium"
        return finding

class LLMCore:
    def __init__(self, api_key: str):
        self.api_key = api_key
        # In real life, use openai or litellm here

    def analyze(self, finding: Dict[str, Any]) -> Dict[str, Any]:
        """Mock LLM analysis to classify, generate checklists, and estimate bounty."""
        logger.info(f"LLM analyzing finding: {finding.get('title')}")

        # Mock Response
        # Imagine an LLM took in finding and gave this structured output back.
        analysis = {
            "is_false_positive": False,
            "classification": finding.get("type", "misconfiguration"),
            "bounty_estimate": "$0 - $50 (Info/Low)",
            "validation_checklist": [
                "1. Connect to the endpoint manually using curl or nc.",
                "2. Observe the banner or HTTP response headers.",
                "3. Verify if the exposed service requires authentication."
            ]
        }

        # Modify based on severity or type just for variety in mock
        if finding.get("severity") in ["high", "critical"]:
            analysis["bounty_estimate"] = "$1000 - $5000"
            analysis["validation_checklist"].append("4. Attempt to verify data exposure without extracting sensitive PII.")

        finding["llm_analysis"] = json.dumps(analysis)
        finding["validation_steps"] = analysis["validation_checklist"]
        finding["bounty_value_estimate"] = analysis["bounty_estimate"]
        finding["status"] = "false_positive" if analysis["is_false_positive"] else "open"

        return finding

class AnalyzerService:
    def __init__(self):
        self.rule_engine = RuleEngine()
        self.llm_core = LLMCore(settings.LLM_API_KEY)

    def process_findings(self, findings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        processed = []
        for f in findings:
            # 1. Apply Rule Engine (deterministic)
            f = self.rule_engine.evaluate(f)

            # 2. Apply LLM Core (contextual analysis & checklists)
            f = self.llm_core.analyze(f)

            # 3. Apply Vector Embeddings (Clustering similar findings)
            # In MVP, this is a mock implementation that runs on the current scan's findings.
            from app.services.vector_store import vector_store

            # Simple mock clustering check using the title + description as text content
            text_content = f"{f.get('title', '')} {f.get('description', '')}"

            # Realistically, this would query across all projects or target scopes
            similar_ids = vector_store.find_similar(text_content)

            if similar_ids:
                logger.info(f"Clustered finding: Similar to {len(similar_ids)} existing findings.")
                f["clustered_with"] = similar_ids
            else:
                f["clustered_with"] = []

            # Assume finding ID is assigned later but added to vector store for now with mock ID 0
            vector_store.add_finding(finding_id=f.get("id", 0), text_content=text_content)

            processed.append(f)
        return processed
