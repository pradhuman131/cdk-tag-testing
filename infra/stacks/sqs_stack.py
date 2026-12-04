from aws_cdk import (
    Stack,
    Tags,
    RemovalPolicy,
    CfnResource,
    aws_sqs as sqs
)
from constructs import Construct


class SqsTestStack(Stack):

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        config: dict,
        **kwargs
    ):
        super().__init__(scope, construct_id, **kwargs)

        # Keep the stack alive when the queue is deleted.
        CfnResource(
            self,
            "Placeholder",
            type="AWS::CloudFormation::WaitConditionHandle"
        )

        if config["enabled"]:
            queue = sqs.Queue(
                self,
                "TestQueue",
                queue_name="cdk-test-queue",
                removal_policy=RemovalPolicy.DESTROY
            )

            for key, value in config["tags"].items():
                Tags.of(queue).add(key, value)