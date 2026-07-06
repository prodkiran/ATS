"""History Lambda — returns past analysis results from DynamoDB."""

import json
import os
import boto3
from boto3.dynamodb.conditions import Key

dynamodb = boto3.resource("dynamodb")
TABLE = dynamodb.Table(os.environ["RESULTS_TABLE"])


def handler(event, context):
    headers = {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"}

    try:
        params = event.get("queryStringParameters") or {}
        analysis_id = params.get("analysis_id")

        if analysis_id:
            resp = TABLE.query(
                KeyConditionExpression=Key("analysis_id").eq(analysis_id),
                ScanIndexForward=False,
                Limit=1,
            )
            items = resp.get("Items", [])
            if not items:
                return {
                    "statusCode": 404,
                    "headers": headers,
                    "body": json.dumps({"error": "Analysis not found"}),
                }
            return {
                "statusCode": 200,
                "headers": headers,
                "body": json.dumps(items[0], default=str),
            }

        resp = TABLE.scan(Limit=20)
        items = sorted(resp.get("Items", []), key=lambda x: x.get("timestamp", 0), reverse=True)

        summaries = [
            {
                "analysis_id": i["analysis_id"],
                "timestamp": i.get("timestamp"),
                "filename": i.get("filename"),
                "overall_score": i.get("overall_score"),
                "verdict": i.get("verdict"),
            }
            for i in items
        ]

        return {
            "statusCode": 200,
            "headers": headers,
            "body": json.dumps({"history": summaries}),
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "headers": headers,
            "body": json.dumps({"error": str(e)}),
        }
