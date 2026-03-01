import typer
import requests
import json
import os

app = typer.Typer(help="AI-Powered Bug Bounty Assistant CLI")

API_BASE = os.getenv("BUGBOUNTY_API_URL", "http://127.0.0.1:8000/api/v1")

@app.command()
def create_project(name: str, description: str = ""):
    """Create a new bug bounty project."""
    response = requests.post(f"{API_BASE}/projects", json={"name": name, "description": description})
    if response.status_code == 200:
        typer.echo(f"Project created: {response.json()}")
    else:
        typer.echo(f"Error: {response.text}")

@app.command()
def upload_scan(project_id: int, target_id: int, tool: str, file_path: str):
    """Upload scan results for analysis."""
    if not os.path.exists(file_path):
        typer.echo(f"File not found: {file_path}")
        raise typer.Exit(1)

    with open(file_path, "rb") as f:
        files = {"file": f}
        data = {"project_id": project_id, "target_id": target_id, "tool": tool}
        response = requests.post(f"{API_BASE}/scans/upload", data=data, files=files)

    if response.status_code == 200:
        typer.echo(f"Upload successful: {response.json()}")
    else:
        typer.echo(f"Error: {response.text}")

@app.command()
def get_findings(project_id: int):
    """Get all findings for a project."""
    response = requests.get(f"{API_BASE}/projects/{project_id}/findings")
    if response.status_code == 200:
        typer.echo(json.dumps(response.json(), indent=2))
    else:
        typer.echo(f"Error: {response.text}")

@app.command()
def get_finding(finding_id: int):
    """Get detailed finding info."""
    response = requests.get(f"{API_BASE}/findings/{finding_id}")
    if response.status_code == 200:
        typer.echo(json.dumps(response.json(), indent=2))
    else:
        typer.echo(f"Error: {response.text}")

if __name__ == "__main__":
    app()
