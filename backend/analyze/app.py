"""Analyze Lambda — reads resume from S3, scores against job description, stores in DynamoDB."""

import json
import os
import time
import boto3
from scoring import analyze_resume
from parsing import extract_text

s3 = boto3.client("s3")
dynamodb = boto3.resource("dynamodb")

BUCKET = os.environ["RESUME_BUCKET"]
TABLE = dynamodb.Table(os.environ["RESULTS_TABLE"])


def handler(event, context):
    headers = {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"}

    try:
        body = json.loads(event.get("body") or "{}")
        analysis_id = body.get("analysis_id")
        s3_key = body.get("s3_key")
        job_description = body.get("job_description", "")
        filename = body.get("filename", "resume.pdf")

        if not analysis_id or not s3_key:
            return {
                "statusCode": 400,
                "headers": headers,
                "body": json.dumps({"error": "analysis_id and s3_key are required"}),
            }

        if not job_description.strip():
            return {
                "statusCode": 400,
                "headers": headers,
                "body": json.dumps({"error": "job_description is required"}),
            }

        obj = s3.get_object(Bucket=BUCKET, Key=s3_key)
        file_data = obj["Body"].read()
        content_type = obj.get("ContentType", "application/pdf")

        resume_text = extract_text(file_data, content_type, filename)
        if len(resume_text.strip()) < 20:
            return {
                "statusCode": 422,
                "headers": headers,
                "body": json.dumps({"error": "Could not extract meaningful text from resume"}),
            }

        result = analyze_resume(resume_text, job_description)
        timestamp = int(time.time())

        item = {
            "analysis_id": analysis_id,
            "timestamp": timestamp,
            "filename": filename,
            "s3_key": s3_key,
            "job_description_preview": job_description[:200],
            "overall_score": result["overall_score"],
            "verdict": result["verdict"],
            "result": result,
        }
        TABLE.put_item(Item=item)

        return {
            "statusCode": 200,
            "headers": headers,
            "body": json.dumps({
                "analysis_id": analysis_id,
                "timestamp": timestamp,
                **result,
            }),
        }
    except ValueError as e:
        return {
            "statusCode": 422,
            "headers": headers,
            "body": json.dumps({"error": str(e)}),
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "headers": headers,
            "body": json.dumps({"error": str(e)}),
        }
