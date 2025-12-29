#!/bin/bash

# Phase V Advanced Cloud Deployment
# Kafka Topic Initialization Script
# Creates topics required by the event-driven architecture

set -e

KAFKA_BROKER=${KAFKA_BROKER:-redpanda:9092}
PARTITIONS=${PARTITIONS:-3}
REPLICATION_FACTOR=${REPLICATION_FACTOR:-1}

echo "Initializing Kafka topics..."
echo "Kafka broker: $KAFKA_BROKER"

# Wait for Kafka to be ready
echo "Waiting for Kafka broker to be ready..."
for i in {1..30}; do
    if rpk topic list --brokers=$KAFKA_BROKER > /dev/null 2>&1; then
        echo "Kafka broker is ready!"
        break
    fi
    echo "Attempt $i/30: Kafka not ready yet, waiting..."
    sleep 2
done

# Create topic: task-events
echo "Creating topic: task-events"
rpk topic create task-events \
    --brokers=$KAFKA_BROKER \
    --partitions=$PARTITIONS \
    --replication-factor=$REPLICATION_FACTOR \
    --config cleanup.policy=compact \
    --config retention.ms=2592000000 \
    2>/dev/null || echo "Topic 'task-events' already exists or creation skipped"

# Create topic: reminders
echo "Creating topic: reminders"
rpk topic create reminders \
    --brokers=$KAFKA_BROKER \
    --partitions=$PARTITIONS \
    --replication-factor=$REPLICATION_FACTOR \
    --config cleanup.policy=compact \
    2>/dev/null || echo "Topic 'reminders' already exists or creation skipped"

# Create topic: task-updates
echo "Creating topic: task-updates"
rpk topic create task-updates \
    --brokers=$KAFKA_BROKER \
    --partitions=$PARTITIONS \
    --replication-factor=$REPLICATION_FACTOR \
    --config cleanup.policy=delete \
    --config retention.ms=604800000 \
    2>/dev/null || echo "Topic 'task-updates' already exists or creation skipped"

# Create topic: audit-events
echo "Creating topic: audit-events"
rpk topic create audit-events \
    --brokers=$KAFKA_BROKER \
    --partitions=$PARTITIONS \
    --replication-factor=$REPLICATION_FACTOR \
    --config cleanup.policy=compact \
    --config retention.ms=-1 \
    2>/dev/null || echo "Topic 'audit-events' already exists or creation skipped"

echo "Kafka topics initialized successfully!"
rpk topic list --brokers=$KAFKA_BROKER
