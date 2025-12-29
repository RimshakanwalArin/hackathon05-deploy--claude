#!/bin/bash
# [T016] Kafka Topics Initialization Script (Bash)
# Create Phase V topics using kafka-topics.sh

set -e

# Configuration
KAFKA_HOME=${KAFKA_HOME:-/opt/kafka}
BOOTSTRAP_SERVERS=${BOOTSTRAP_SERVERS:-localhost:9092}
TOPICS_CONFIG_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/topics"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Kafka tools are available
check_kafka_tools() {
    if [ ! -f "$KAFKA_HOME/bin/kafka-topics.sh" ]; then
        log_error "kafka-topics.sh not found at $KAFKA_HOME/bin/"
        log_error "Please set KAFKA_HOME environment variable"
        exit 1
    fi
}

# Create a topic
create_topic() {
    local topic_name=$1
    local partitions=$2
    local replication_factor=$3
    local retention_ms=$4
    local compression_type=$5

    log_info "Creating topic: $topic_name"

    $KAFKA_HOME/bin/kafka-topics.sh \
        --create \
        --bootstrap-server "$BOOTSTRAP_SERVERS" \
        --topic "$topic_name" \
        --partitions "$partitions" \
        --replication-factor "$replication_factor" \
        --config "retention.ms=$retention_ms" \
        --config "compression.type=$compression_type" \
        --config "min.insync.replicas=2" \
        --if-not-exists || {
        log_error "Failed to create topic: $topic_name"
        return 1
    }

    log_info "✓ Topic created: $topic_name"
}

# List all topics
list_topics() {
    log_info "Listing Kafka topics..."
    $KAFKA_HOME/bin/kafka-topics.sh \
        --list \
        --bootstrap-server "$BOOTSTRAP_SERVERS"
}

# Describe a topic
describe_topic() {
    local topic_name=$1
    log_info "Describing topic: $topic_name"
    $KAFKA_HOME/bin/kafka-topics.sh \
        --describe \
        --bootstrap-server "$BOOTSTRAP_SERVERS" \
        --topic "$topic_name"
}

# Describe all Phase V topics
describe_all_topics() {
    log_info "Describing Phase V topics..."
    for topic in "task-events" "task-updates" "reminders" "audit-events"; do
        describe_topic "$topic" || true
        echo ""
    done
}

# Create all Phase V topics
create_all_topics() {
    log_info "Creating Phase V topics..."

    # task-events: 4 partitions, 7 days retention
    create_topic "task-events" 4 3 "604800000" "snappy" || return 1

    # task-updates: 4 partitions, 7 days retention
    create_topic "task-updates" 4 3 "604800000" "snappy" || return 1

    # reminders: 3 partitions, 3 days retention (time-sensitive)
    create_topic "reminders" 3 3 "259200000" "snappy" || return 1

    # audit-events: 2 partitions, 365 days retention (compliance)
    create_topic "audit-events" 2 3 "31536000000" "snappy" || return 1

    log_info "✓ All topics created successfully"
}

# Delete Phase V topics (dangerous!)
delete_all_topics() {
    log_warn "This will DELETE all Phase V topics!"
    read -p "Type 'delete' to confirm: " confirm
    if [ "$confirm" != "delete" ]; then
        log_info "Cancelled"
        return 1
    fi

    for topic in "task-events" "task-updates" "reminders" "audit-events"; do
        log_warn "Deleting topic: $topic"
        $KAFKA_HOME/bin/kafka-topics.sh \
            --delete \
            --bootstrap-server "$BOOTSTRAP_SERVERS" \
            --topic "$topic" || true
    done

    log_info "Topics deleted"
}

# Validate all Phase V topics exist
validate_topics() {
    log_info "Validating Phase V topics..."
    local all_exist=true

    for topic in "task-events" "task-updates" "reminders" "audit-events"; do
        if $KAFKA_HOME/bin/kafka-topics.sh \
            --describe \
            --bootstrap-server "$BOOTSTRAP_SERVERS" \
            --topic "$topic" &>/dev/null; then
            log_info "✓ $topic exists"
        else
            log_error "✗ $topic NOT FOUND"
            all_exist=false
        fi
    done

    if [ "$all_exist" = true ]; then
        log_info "✓ All Phase V topics validated"
        return 0
    else
        log_error "Some topics are missing"
        return 1
    fi
}

# Main function
main() {
    case "${1:-help}" in
        create)
            check_kafka_tools
            create_all_topics
            ;;
        list)
            check_kafka_tools
            list_topics
            ;;
        describe)
            check_kafka_tools
            if [ -z "$2" ]; then
                describe_all_topics
            else
                describe_topic "$2"
            fi
            ;;
        validate)
            check_kafka_tools
            validate_topics
            ;;
        delete)
            check_kafka_tools
            delete_all_topics
            ;;
        *)
            cat << EOF
Usage: $0 {create|list|describe|validate|delete}

Commands:
  create          Create all Phase V topics
  list            List all Kafka topics
  describe        Describe Phase V topics (or specific topic)
  validate        Validate Phase V topics exist
  delete          Delete Phase V topics (requires confirmation)

Environment Variables:
  KAFKA_HOME      Path to Kafka installation (default: /opt/kafka)
  BOOTSTRAP_SERVERS  Kafka brokers (default: localhost:9092)

Examples:
  $0 create
  BOOTSTRAP_SERVERS=kafka:9092 $0 describe
  $0 validate
EOF
            exit 1
            ;;
    esac
}

main "$@"
