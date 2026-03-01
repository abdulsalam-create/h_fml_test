from app.services.analyzer import RuleEngine, AnalyzerService
from app.services.guardrails import EthicalGuardrail

def test_rule_engine_downgrades():
    engine = RuleEngine()
    finding = {"title": "Out of date software found", "severity": "high"}
    evaluated = engine.evaluate(finding)

    assert evaluated["severity"] == "medium"

def test_ethical_guardrail():
    guardrail = EthicalGuardrail()

    assert guardrail.validate_action("nmap -p 80 target.com") == True
    assert guardrail.validate_action("sqlmap -u target.com --os-shell") == False
    assert guardrail.validate_action("rm -rf /") == False

def test_sanitize_checklist():
    guardrail = EthicalGuardrail()
    checklist = [
        "1. Verify the endpoint manually.",
        "2. Run sqlmap --os-shell to confirm SQLi.",
        "3. Check headers."
    ]

    safe_steps = guardrail.sanitize_checklist(checklist)
    assert len(safe_steps) == 3
    assert safe_steps[0] == checklist[0]
    assert "[REDACTED" in safe_steps[1]
    assert safe_steps[2] == checklist[2]

def test_analyzer_service():
    service = AnalyzerService()
    findings = [{"title": "XSS Found", "severity": "high", "type": "xss"}]

    processed = service.process_findings(findings)
    assert len(processed) == 1
    assert "llm_analysis" in processed[0]
    assert "validation_steps" in processed[0]
    assert "bounty_value_estimate" in processed[0]
