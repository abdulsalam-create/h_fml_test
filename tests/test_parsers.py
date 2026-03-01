import pytest
import json
from app.services.parsers import ParserFactory, NmapParser, NucleiParser

def test_parser_factory():
    nmap_parser = ParserFactory.get_parser("nmap")
    nuclei_parser = ParserFactory.get_parser("nuclei")

    assert isinstance(nmap_parser, NmapParser)
    assert isinstance(nuclei_parser, NucleiParser)

    with pytest.raises(ValueError):
        ParserFactory.get_parser("unknown")

def test_nmap_parser_mock_json():
    parser = ParserFactory.get_parser("nmap")

    raw_json = json.dumps({
        "hosts": [
            {
                "ip": "127.0.0.1",
                "ports": [
                    {"portid": "80", "state": "open", "service": "http"},
                    {"portid": "443", "state": "closed", "service": "https"}
                ]
            }
        ]
    })

    findings = parser.parse(raw_json)
    assert len(findings) == 1
    assert findings[0]["title"] == "Open Port: 80 (http)"
    assert findings[0]["severity"] == "info"

def test_nmap_parser_fallback():
    parser = ParserFactory.get_parser("nmap")
    findings = parser.parse("Nmap scan report... Port 80 is open")

    assert len(findings) == 1
    assert "Open Port Detected" in findings[0]["title"]

def test_nuclei_parser():
    parser = ParserFactory.get_parser("nuclei")
    raw_data = '{"info": {"name": "Test Vuln", "severity": "high"}, "type": "http"}\n{"info": {"name": "Second Vuln", "severity": "low"}, "type": "dns"}'

    findings = parser.parse(raw_data)
    assert len(findings) == 2
    assert findings[0]["title"] == "Test Vuln"
    assert findings[0]["severity"] == "high"
    assert findings[1]["title"] == "Second Vuln"
