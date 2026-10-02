#!/usr/bin/env bash
# Removes log objects first, then deletes the CloudFormation stack and package bucket.
set -Eeuo pipefail

if [[ ! -f .deployment.env ]]; then
  echo "Missing .deployment.env. Set STACK_NAME, AWS_REGION, LOG_BUCKET and ARTIFACT_BUCKET first." >&2
  exit 1
fi

# shellcheck disable=SC1091
source .deployment.env
echo "Removing uploaded batches from s3://$LOG_BUCKET ..."
aws s3 rm "s3://$LOG_BUCKET" --recursive --region "$AWS_REGION" || true

echo "Deleting CloudFormation stack: $STACK_NAME"
aws cloudformation delete-stack --stack-name "$STACK_NAME" --region "$AWS_REGION"
aws cloudformation wait stack-delete-complete --stack-name "$STACK_NAME" --region "$AWS_REGION"

echo "Removing deployment artifacts from s3://$ARTIFACT_BUCKET ..."
aws s3 rm "s3://$ARTIFACT_BUCKET" --recursive --region "$AWS_REGION" || true
aws s3api delete-bucket --bucket "$ARTIFACT_BUCKET" --region "$AWS_REGION"

rm -f .deployment.env packaged-template.yaml
echo "Teardown complete: application stack and artifact bucket were removed."
