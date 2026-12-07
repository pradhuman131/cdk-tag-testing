import json
import os
from pathlib import Path

import aws_cdk as cdk

from stacks.sqs_stack import SqsTestStack
from stacks.s3_stack import S3TestStack


app = cdk.App(analytics_reporting=False)

test_case = app.node.try_get_context("testCase")

config_path = (
    Path(__file__).parent
    / "config"
    / "test-cases.json"
)

with open(config_path) as file:
    test_cases = json.load(file)

if test_case not in test_cases:
    raise ValueError(f"Invalid test case: {test_case}")

config = dict(test_cases[test_case])

env = cdk.Environment(
    account=os.environ["CDK_DEFAULT_ACCOUNT"],
    region=os.environ["CDK_DEFAULT_REGION"]
)

stack_classes = {
    "sqs": SqsTestStack,
    "s3": S3TestStack
}

stack_class = stack_classes[config["service"]]

stack_class(
    app,
    config["stack"],
    config=config,
    env=env,
    synthesizer=cdk.DefaultStackSynthesizer(
        qualifier="testiac"
    )
)

print(f"Test Case: {test_case}")
print(f"Test Name: {config['name']}")
print(f"Expected Result: {config['expected']}")

app.synth()