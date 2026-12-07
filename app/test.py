
import boto3
import json

region = "us-east-1"
model_id = "amazon.titan-embed-text-v2:0"

client = boto3.client(
    "bedrock-runtime",
    region_name=region
)

try:
    response = client.invoke_model(
        modelId=model_id,
        body=json.dumps({
            "inputText": "Testing ATLAS Enterprise AI",
            "dimensions": 1024,
            "normalize": True
        }),
        contentType="application/json",
        accept="application/json"
    )

    result = json.loads(response["body"].read())

    print("SUCCESS: Bedrock embedding working!")
    print("Embedding dimensions:", len(result["embedding"]))

except Exception as e:
    print("BEDROCK ERROR:", type(e).__name__)
    print("DETAILS:", str(e))
