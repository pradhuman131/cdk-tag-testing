import aws_cdk as cdk

from aws_cdk import (
    aws_s3 as s3,
    aws_iam as iam,
    custom_resources as cr
)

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

        # Existing bucket operations
        if config.get("execution") == "custom_resource":
            self.test_existing_bucket(config)
            return

        # Delete CloudFormation-managed bucket
        if not config["enabled"]:
            cdk.CfnResource(
                self,
                "Placeholder",
                type="AWS::CloudFormation::WaitConditionHandle"
            )
            return

        # Create or update CloudFormation-managed bucket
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

    def test_existing_bucket(self, config):

        bucket_name = (
            f'{config["resourceName"]}'
            f'-{self.account}-{self.region}'
        )

        bucket_arn = f"arn:aws:s3:::{bucket_name}"

        operation = config["operation"]

        # S307 - Update existing bucket
        if operation == "update_versioning":

            service = "S3"
            action = "putBucketVersioning"

            parameters = {
                "Bucket": bucket_name,
                "ExpectedBucketOwner": self.account,
                "VersioningConfiguration": {
                    "Status": "Enabled"
                }
            }

        # S308 - Delete existing bucket
        elif operation == "delete_bucket":

            service = "S3"
            action = "deleteBucket"

            parameters = {
                "Bucket": bucket_name,
                "ExpectedBucketOwner": self.account
            }

        # S309 - Add tag
        elif operation == "add_tag":

            service = "S3Control"
            action = "tagResource"

            parameters = {
                "AccountId": self.account,
                "ResourceArn": bucket_arn,
                "Tags": [
                    {
                        "Key": "Project",
                        "Value": "testiac"
                    }
                ]
            }

        # S310 - Enable ABAC
        elif operation == "enable_abac":

            service = "S3"
            action = "putBucketAbac"

            parameters = {
                "Bucket": bucket_name,
                "ExpectedBucketOwner": self.account,
                "AbacStatus": {
                    "Status": "Enabled"
                }
            }

        # S311 - Remove tag
        elif operation == "remove_tag":

            service = "S3Control"
            action = "untagResource"

            parameters = {
                "AccountId": self.account,
                "ResourceArn": bucket_arn,
                "TagKeys": ["Project"]
            }

        else:
            raise ValueError(
                f"Unsupported operation: {operation}"
            )

        sdk_call = cr.AwsSdkCall(
            service=service,
            action=action,
            parameters=parameters,
            physical_resource_id=cr.PhysicalResourceId.of(
                f"{operation}-{bucket_name}"
            )
        )

        cr.AwsCustomResource(
            self,
            "ExistingBucketOperation",
            function_name=f"testiac-{self.stack_name}-provider",
            on_create=sdk_call,
            on_update=sdk_call,
            policy=cr.AwsCustomResourcePolicy.from_sdk_calls(
                resources=[bucket_arn]
            ),
            install_latest_aws_sdk=True
        )