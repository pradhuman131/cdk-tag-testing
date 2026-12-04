import json
import os
from pathlib import Path

import aws_cdk as cdk
from stacks.sqs_stack import SqsTestStack

app = cdk.App()

test_case = app.node.try_get_context("testCase") or "TC01"

config_path = (
    Path(__file__).parent / "config" / "test-cases.json"
)

with open(config_path) as file:
    test_cases = json.load(file)

if test_case not in test_cases:
    raise ValueError(f"Invalid test case: {test_case}")

SqsTestStack(
    app,
    "SqsTestStack",
    config=test_cases[test_case],
    env=cdk.Environment(
        account=os.environ["CDK_DEFAULT_ACCOUNT"],
        region=os.environ["CDK_DEFAULT_REGION"]
    )
)

app.synth()