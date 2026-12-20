
import boto3
from botocore.exceptions import ClientError, BotoCoreError

# Connect using our new AWS profile
session = boto3.Session(
    profile_name="datapilot",
    region_name="ap-south-1"
)

# Create Amazon Bedrock Runtime client
bedrock = session.client("bedrock-runtime")

# Amazon Nova Lite APAC inference profile
MODEL_ID = "apac.amazon.nova-lite-v1:0"

try:
    print("Connecting to Amazon Bedrock...")

    response = bedrock.converse(
        modelId=MODEL_ID,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "text": "You are an AI data analyst. Explain how you can help analyze a CSV sales dataset."
                    }
                ]
            }
        ],
        inferenceConfig={
            "maxTokens": 500,
            "temperature": 0.7
        }
    )

    answer = response["output"]["message"]["content"][0]["text"]

    print("\nAmazon Bedrock Response:")
    print(answer)

    print("\nInput tokens:", response["usage"]["inputTokens"])
    print("Output tokens:", response["usage"]["outputTokens"])

except ClientError as error:
    print("AWS Service Error:")
    print(error)

except BotoCoreError as error:
    print("AWS Connection Error:")
    print(error)
