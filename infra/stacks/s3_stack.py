import aws_cdk as cdk
from aws_cdk import aws_s3 as s3
from constructs import Construct


class S3TestStack(cdk.Stack):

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

        properties = {
            "bucket_name": (
                f'{config["resourceName"]}'
                f'-{self.account}-{self.region}'
            )
        }

        if "abacStatus" in config:
            properties["abac_status"] = config["abacStatus"]

        if config.get("tags"):
            properties["tags"] = [
                cdk.CfnTag(key=key, value=value)
                for key, value in config["tags"].items()
            ]

        if config.get("versioningStatus"):
            properties["versioning_configuration"] = (
                s3.CfnBucket.VersioningConfigurationProperty(
                    status=config["versioningStatus"]
                )
            )

        bucket = s3.CfnBucket(
            self,
            "TestBucket",
            **properties
        )

        bucket.apply_removal_policy(
            cdk.RemovalPolicy.DESTROY
        )