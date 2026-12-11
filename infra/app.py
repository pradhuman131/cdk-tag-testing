import json
import os
from pathlib import Path

import aws_cdk as cdk

from stacks.sqs_stack import SqsTestStack
from stacks.s3_stack import S3TestStack
from stacks.security_test_stack import SecurityTestStack
from stacks.data_protection_stack import DataProtectionStack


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

qualifier = config.get("qualifier", "testiac")

synthesizer = cdk.DefaultStackSynthesizer(
    qualifier=qualifier
)

if config["service"] == "security":

    SecurityTestStack(
        app,
        config["stack"],
        env=env,
        synthesizer=synthesizer
    )

else:

    stack_classes = {
        "sqs": SqsTestStack,
        "s3": S3TestStack,
        "data_protection": DataProtectionStack
    }

    stack_class = stack_classes[config["service"]]

    stack_class(
        app,
        config["stack"],
        config=config,
        env=env,
        synthesizer=synthesizer
    )

app.synth()