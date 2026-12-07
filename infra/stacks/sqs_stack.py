import aws_cdk as cdk

from aws_cdk import aws_sqs as sqs
from constructs import Construct


class SqsTestStack(cdk.Stack):

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        config: dict,
        **kwargs
    ):
        super().__init__(scope, construct_id, **kwargs)

        if not config["enabled"]:
            cdk.CfnResource(
                self,
                "Placeholder",
                type="AWS::CloudFormation::WaitConditionHandle"
            )
            return

        queue = sqs.CfnQueue(
            self,
            "TestQueue",
            queue_name=config["resourceName"],
            visibility_timeout=config.get(
                "visibilityTimeout", 30
            ),
            tags=[
                cdk.CfnTag(key=key, value=value)
                for key, value in config["tags"].items()
            ]
        )

        queue.apply_removal_policy(
            cdk.RemovalPolicy.DESTROY
        )