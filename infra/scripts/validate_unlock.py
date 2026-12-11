import boto3
import json
import sys

STACK_NAME = "DataProtectionTestStack"
LOGICAL_ID = "ProtectedBucket"

cfn = boto3.client("cloudformation")

stack = cfn.describe_stacks(
    StackName=STACK_NAME
)["Stacks"][0]

if stack["StackStatus"] not in [
    "CREATE_COMPLETE",
    "UPDATE_COMPLETE"
]:
    sys.exit("BLOCKED: Stack is not in a stable state")

if not stack.get("EnableTerminationProtection"):
    sys.exit("BLOCKED: Stack termination protection is disabled")

response = cfn.get_template(
    StackName=STACK_NAME,
    TemplateStage="Original"
)

template = response["TemplateBody"]

if isinstance(template, str):
    template = json.loads(template)

bucket = template.get("Resources", {}).get(LOGICAL_ID)

if not bucket:
    sys.exit("BLOCKED: Bucket is not managed by this stack")

if bucket["Type"] != "AWS::S3::Bucket":
    sys.exit("BLOCKED: Unexpected resource type")

if bucket.get("DeletionPolicy") != "Delete":
    sys.exit(
        "BLOCKED: DeletionPolicy must be changed "
        "in a previous deployment"
    )

if bucket.get("UpdateReplacePolicy") != "Retain":
    sys.exit("BLOCKED: Replacement protection is missing")

print("PASS: Previously deployed removal policy is Delete")