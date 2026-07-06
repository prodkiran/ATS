"""Upload Lambda — generates presigned S3 URL for resume upload."""

import json
import os
import uuid
import boto3

s3 = boto3.client("s3")
BUCKET = os.environ["RESUME_BUCKET"]
ALLOWED_TYPES = {"application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "text/plain"}


def handler(event, context):
    headers = {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"}

    try:
        body = json.loads(event.get("body") or "{}")
        filename = body.get("filename", "resume.pdf")
        content_type = body.get("content_type", "application/pdf")

        if content_type not in ALLOWED_TYPES:
            return {
                "statusCode": 400,
                "headers": headers,
                "body": json.dumps({"error": f"Unsupported type: {content_type}. Use PDF, DOCX, or TXT."}),
            }

        analysis_id = str(uuid.uuid4())
        ext = filename.rsplit(".", 1)[-1] if "." in filename else "pdf"
        s3_key = f"uploads/{analysis_id}.{ext}"

        presigned_url = s3.generate_presigned_url(
            "put_object",
            Params={"Bucket": BUCKET, "Key": s3_key, "ContentType": content_type},
            ExpiresIn=300,
        )

        return {
            "statusCode": 200,
            "headers": headers,
            "body": json.dumps({
                "analysis_id": analysis_id,
                "upload_url": presigned_url,
                "s3_key": s3_key,
                "expires_in": 300,
            }),
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "headers": headers,
            "body": json.dumps({"error": str(e)}),
        }
