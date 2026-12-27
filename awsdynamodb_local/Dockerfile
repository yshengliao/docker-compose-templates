ARG DYNAMODB_IMAGE=amazon/dynamodb-local:3.1.0
FROM ${DYNAMODB_IMAGE}
USER root
# Prepare named-volume mountpoint for the upstream non-root user.
RUN mkdir -p /home/dynamodblocal/data && chown 1000:1000 /home/dynamodblocal/data
USER 1000:1000
