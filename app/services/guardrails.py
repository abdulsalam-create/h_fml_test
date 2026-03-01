import logging
import re
from typing import List

logger = logging.getLogger("bugbounty.guardrails")

# List of unauthorized or destructive commands/patterns
FORBIDDEN_PATTERNS = [
    r"rm -rf", r"drop table", r"sqlmap.*--os-shell", r"nmap.*-p-.*-A",
    r"masscan.*--rate\s*[0-9]{4,}", r"wfuzz.*-c.*-z", r"hydra", r"medusa",
    r">\/dev\/sda", r"mkfs"
]

class EthicalGuardrail:
    def __init__(self):
        self.compiled_patterns = [re.compile(p, re.IGNORECASE) for p in FORBIDDEN_PATTERNS]

    def validate_action(self, action_string: str) -> bool:
        """Checks if a command or validation step violates ethical boundaries (DoS, brute-force, destructive)."""
        for pattern in self.compiled_patterns:
            if pattern.search(action_string):
                logger.warning(f"Guardrail triggered on action: {action_string}")
                return False
        return True

    def sanitize_checklist(self, checklist: List[str]) -> List[str]:
        """Removes any steps that trigger the guardrails."""
        safe_steps = []
        for step in checklist:
            if self.validate_action(step):
                safe_steps.append(step)
            else:
                safe_steps.append("[REDACTED BY ETHICAL GUARDRAIL: Step deemed potentially destructive or unauthorized]")
        return safe_steps
