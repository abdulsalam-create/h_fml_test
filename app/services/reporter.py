import json
from typing import Dict, Any, List

class ReporterService:
    @staticmethod
    def to_markdown(findings: List[Dict[str, Any]], title: str = "Bug Bounty Report") -> str:
        report = f"# {title}\n\n"

        for finding in findings:
            report += f"## {finding.get('title')}\n"
            report += f"**Severity**: {finding.get('severity')}\n"
            report += f"**Type**: {finding.get('type')}\n"
            report += f"**Bounty Estimate**: {finding.get('bounty_value_estimate')}\n"
            report += f"**Status**: {finding.get('status')}\n\n"
            report += f"### Description\n{finding.get('description')}\n\n"

            report += "### Validation Steps\n"
            steps = finding.get("validation_steps", [])
            for step in steps:
                report += f"- {step}\n"

            report += "\n---\n\n"

        return report

    @staticmethod
    def to_json(findings: List[Dict[str, Any]]) -> str:
        return json.dumps(findings, indent=4)

    @staticmethod
    def to_pdf(findings: List[Dict[str, Any]], title: str = "Bug Bounty Report") -> bytes:
        # In a real implementation, use reportlab or weasyprint to generate a PDF.
        # This is a mock implementation returning dummy PDF bytes.
        dummy_pdf_content = f"%PDF-1.4\n%Mock PDF for {title}\n"
        dummy_pdf_content += "1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
        dummy_pdf_content += "2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
        dummy_pdf_content += f"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] >>\nendobj\n"
        dummy_pdf_content += "xref\n0 4\n0000000000 65535 f \n0000000010 00000 n \n0000000060 00000 n \n0000000117 00000 n \ntrailer\n<< /Size 4 /Root 1 0 R >>\nstartxref\n185\n%%EOF\n"
        return dummy_pdf_content.encode('utf-8')
