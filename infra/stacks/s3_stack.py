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

        bucket_name = (
            f"{config['resourceName']}"
            f"-{self.account}-{self.region}"
        )

        properties = {
            "bucket_name": bucket_name
        }

        if config["tags"]:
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

        if config.get("lifecycleDays"):
            properties["lifecycle_configuration"] = (
                s3.CfnBucket.LifecycleConfigurationProperty(
                    rules=[
                        s3.CfnBucket.RuleProperty(
                            id="TestLifecycleRule",
                            status="Enabled",
                            expiration_in_days=config[
                                "lifecycleDays"
                            ]
                        )
                    ]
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