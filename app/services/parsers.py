import json
from typing import List, Dict, Any

class BaseParser:
    def parse(self, raw_data: str) -> List[Dict[str, Any]]:
        raise NotImplementedError("Parsers must implement the parse method")


class NmapParser(BaseParser):
    def parse(self, raw_data: str) -> List[Dict[str, Any]]:
        # In a real scenario, this would parse Nmap XML or grepable output.
        # For MVP, assuming a simplistic JSON array or just generating a basic finding
        # if the word 'open' is found as a mock logic.
        findings = []
        try:
            # Let's assume input is JSON for nmap output wrapper for now.
            data = json.loads(raw_data)
            for host in data.get("hosts", []):
                for port in host.get("ports", []):
                    if port.get("state") == "open":
                        findings.append({
                            "title": f"Open Port: {port.get('portid')} ({port.get('service', 'unknown')})",
                            "description": f"Port {port.get('portid')} is open on {host.get('ip', 'unknown')}.",
                            "severity": "info",
                            "type": "misconfiguration",
                            "raw_data": port
                        })
        except json.JSONDecodeError:
            # Fallback mock parsing
            if "open" in raw_data.lower():
                findings.append({
                    "title": "Open Port Detected",
                    "description": "An open port was detected in the raw Nmap output.",
                    "severity": "info",
                    "type": "misconfiguration",
                    "raw_data": {"raw": raw_data}
                })
        return findings


class NucleiParser(BaseParser):
    def parse(self, raw_data: str) -> List[Dict[str, Any]]:
        findings = []
        # Nuclei outputs JSON lines usually.
        for line in raw_data.strip().split('\n'):
            if not line.strip():
                continue
            try:
                vuln = json.loads(line)
                findings.append({
                    "title": vuln.get("info", {}).get("name", "Unknown Vulnerability"),
                    "description": vuln.get("info", {}).get("description", "No description provided."),
                    "severity": vuln.get("info", {}).get("severity", "unknown").lower(),
                    "type": vuln.get("type", "unknown"),
                    "raw_data": vuln
                })
            except json.JSONDecodeError:
                continue
        return findings

class ParserFactory:
    @staticmethod
    def get_parser(tool_name: str) -> BaseParser:
        tool_name = tool_name.lower()
        if tool_name == "nmap":
            return NmapParser()
        elif tool_name == "nuclei":
            return NucleiParser()
        else:
            raise ValueError(f"Unsupported tool: {tool_name}")
