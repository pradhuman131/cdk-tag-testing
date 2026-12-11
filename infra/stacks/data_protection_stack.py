import aws_cdk as cdk
from aws_cdk import aws_s3 as s3
from constructs import Construct


class DataProtectionStack(cdk.Stack):

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        config: dict,
        **kwargs
    ):
        super().__init__(
            scope,
            construct_id,
            termination_protection=True,
            **kwargs
        )

        # Keep the stack alive even after bucket removal.
        cdk.CfnResource(
            self,
            "Placeholder",
            type="AWS::CloudFormation::WaitConditionHandle"
        )

        if not config.get("enabled", True):
            return

        protected = config.get("protected", True)

        properties = {
            "bucket_name": (
                f'{config["resourceName"]}'
                f'-{self.account}-{self.region}'
            ),
            "abac_status": "Enabled",
            "tags": [
                cdk.CfnTag(
                    key="Project",
                    value="testiac"
                )
            ]
        }

        if config.get("versioningStatus"):
            properties["versioning_configuration"] = (
                s3.CfnBucket.VersioningConfigurationProperty(
                    status=config["versioningStatus"]
                )
            )

        bucket = s3.CfnBucket(
            self,
            "ProtectedBucket",
            **properties
        )

        # Keep a predictable logical ID for stack policy.
        bucket.override_logical_id("ProtectedBucket")

        # Default deletion protection.
        bucket.cfn_options.deletion_policy = (
            cdk.CfnDeletionPolicy.RETAIN
            if protected
            else cdk.CfnDeletionPolicy.DELETE
        )

        # Always retain the original bucket on replacement.
        bucket.cfn_options.update_replace_policy = (
            cdk.CfnDeletionPolicy.RETAIN
        )