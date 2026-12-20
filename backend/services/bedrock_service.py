
import os
import boto3

from botocore.exceptions import ClientError, BotoCoreError


class BedrockService:
    """
    Handles communication with Amazon Bedrock.
    """

    def __init__(self):
        self.region = os.getenv("AWS_REGION", "ap-south-1")
        self.profile = os.getenv("AWS_PROFILE", "datapilot")
        self.model_id = os.getenv(
            "BEDROCK_MODEL_ID",
            "apac.amazon.nova-lite-v1:0"
        )

        session = boto3.Session(
            profile_name=self.profile,
            region_name=self.region
        )

        self.client = session.client("bedrock-runtime")

    def generate_response(self, question: str, context: str = "") -> str:
        """
        Generate an AI response using Amazon Nova Lite.
        """

        prompt = f"""
You are DataPilot AI, an intelligent data analyst.

Your job is to help users understand their datasets,
identify trends, explain business metrics and provide
useful recommendations.

Use the supplied dataset context when answering.

Do not invent numerical results or claim that you
analyzed data that was not provided.

Dataset Context:
{context}

User Question:
{question}

Provide a clear, structured and helpful answer.
"""

        try:
            response = self.client.converse(
                modelId=self.model_id,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"text": prompt}
                        ]
                    }
                ],
                inferenceConfig={
                    "maxTokens": 1000,
                    "temperature": 0.4,
                    "topP": 0.9
                }
            )

            return response["output"]["message"]["content"][0]["text"]

        except ClientError as error:
            error_message = error.response.get(
                "Error", {}
            ).get("Message", str(error))

            raise RuntimeError(
                f"Amazon Bedrock error: {error_message}"
            ) from error

        except BotoCoreError as error:
            raise RuntimeError(
                f"AWS connection error: {str(error)}"
            ) from error


# Reusable service instance
bedrock_service = BedrockService()
