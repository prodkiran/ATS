#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend" / "layer" / "python"))
from scoring import analyze_resume

SAMPLE_RESUME = """
John Doe
john.doe@email.com | (555) 123-4567 | linkedin.com/in/johndoe

SUMMARY
Software engineer with 5 years building cloud-native applications on AWS.

EXPERIENCE
Senior Software Engineer — TechCorp (2021–Present)
• Built serverless APIs using AWS Lambda, API Gateway, and DynamoDB
• Designed microservices architecture with Docker and Kubernetes
• Led migration to Python/FastAPI backend, improving latency by 40%

Software Engineer — StartupXYZ (2019–2021)
• Developed React frontend and Node.js REST APIs
• Implemented CI/CD pipelines with GitHub Actions

SKILLS
Python, JavaScript, TypeScript, React, AWS, Docker, Kubernetes, Terraform, PostgreSQL, Git
"""

SAMPLE_JD = """
We are looking for a Senior Software Engineer with strong Python and AWS experience.
Requirements:
- 3+ years Python development
- AWS Lambda, API Gateway, DynamoDB, S3
- Experience with serverless architecture
- React or similar frontend framework
- Docker and Kubernetes
- CI/CD experience
Preferred: Terraform, microservices, FastAPI
"""

if __name__ == "__main__":
    result = analyze_resume(SAMPLE_RESUME, SAMPLE_JD)
    print(f"Overall Score: {result['overall_score']}")
    print(f"Verdict: {result['verdict']}")
    print(f"Suggestions: {result['suggestions']}")
    assert result["overall_score"] > 50, "Score should be reasonable for matching resume"
    print("All tests passed.")
