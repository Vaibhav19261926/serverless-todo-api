import json
import os
import uuid

import boto3
from botocore.exceptions import ClientError

table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])


def response(status, body):
    return {
        "statusCode": status,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
        "body": json.dumps(body),
    }


def lambda_handler(event, context):
    method = event["httpMethod"]
    todo_id = (event.get("pathParameters") or {}).get("id")

    try:
        data = json.loads(event.get("body") or "{}")
    except json.JSONDecodeError:
        return response(400, {"error": "Invalid JSON"})
    if not isinstance(data, dict):
        return response(400, {"error": "Body must be a JSON object"})

    # LIST
    if method == "GET":
        result = table.scan()
        items = result["Items"]
        while "LastEvaluatedKey" in result:
            result = table.scan(ExclusiveStartKey=result["LastEvaluatedKey"])
            items += result["Items"]
        return response(200, items)

    # DELETE
    if method == "DELETE":
        table.delete_item(Key={"id": todo_id})
        return response(200, {"message": "Deleted"})

    # CREATE aur UPDATE ke liye title zaroori hai
    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        return response(400, {"error": "title is required"})
    item = {"id": todo_id or str(uuid.uuid4()), "title": title, "done": bool(data.get("done", False))}

    if method == "POST":
        table.put_item(Item=item)
        return response(201, item)

    if method == "PUT":
        try:
            table.put_item(Item=item, ConditionExpression="attribute_exists(id)")
        except ClientError as e:
            if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
                return response(404, {"error": "Todo not found"})
            raise
        return response(200, item)

    return response(405, {"error": "Method not allowed"})