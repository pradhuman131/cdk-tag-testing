import aws_cdk as cdk

from aws_cdk import custom_resources as cr
from constructs import Construct


class SecurityTestStack(cdk.Stack):

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        **kwargs
    ):
        super().__init__(scope, construct_id, **kwargs)

        queue_name = "testiac-sqs-existing"

        queue_url = (
            f"https://sqs.{self.region}.amazonaws.com/"
            f"{self.account}/{queue_name}"
        )

        queue_arn = (
            f"arn:aws:sqs:{self.region}:"
            f"{self.account}:{queue_name}"
        )

        cr.AwsCustomResource(
            self,
            "DeleteExistingQueue",

            on_create=cr.AwsSdkCall(
                service="SQS",
                action="deleteQueue",
                parameters={
                    "QueueUrl": queue_url
                },
                physical_resource_id=(
                    cr.PhysicalResourceId.of(
                        "DeleteExistingQueue"
                    )
                )
            ),

            policy=cr.AwsCustomResourcePolicy.from_sdk_calls(
                resources=[queue_arn]
            ),

            install_latest_aws_sdk=False
        )