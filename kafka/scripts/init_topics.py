#!/usr/bin/env python3
# [T016] Kafka Topics Initialization Script
# Create Phase V topics with proper configuration

import sys
import logging
from typing import Dict, List, Optional

from kafka.admin import KafkaAdminClient, ConfigResource, ConfigResourceType, NewTopic
from kafka.errors import TopicAlreadyExistsError, KafkaError

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Topic definitions for Phase V
TOPICS_CONFIG = {
    "task-events": {
        "partitions": 4,
        "replication_factor": 3,
        "config": {
            "retention.ms": "604800000",  # 7 days
            "compression.type": "snappy",
            "min.insync.replicas": "2",
            "segment.ms": "86400000",  # 1 day
            "segment.bytes": "1073741824",  # 1 GB
            "cleanup.policy": "delete",
            "unclean.leader.election.enable": "false",
        },
        "description": "Task lifecycle events (created, completed, archived, deleted)"
    },
    "task-updates": {
        "partitions": 4,
        "replication_factor": 3,
        "config": {
            "retention.ms": "604800000",  # 7 days
            "compression.type": "snappy",
            "min.insync.replicas": "2",
            "segment.ms": "86400000",  # 1 day
            "segment.bytes": "1073741824",  # 1 GB
            "cleanup.policy": "delete",
            "log.compaction.enabled": "true",
            "log.compaction.delay.ms": "604800000",
            "unclean.leader.election.enable": "false",
        },
        "description": "Task property updates (title, description, priority, due date)"
    },
    "reminders": {
        "partitions": 3,
        "replication_factor": 3,
        "config": {
            "retention.ms": "259200000",  # 3 days (time-sensitive)
            "compression.type": "snappy",
            "min.insync.replicas": "2",
            "segment.ms": "43200000",  # 12 hours
            "segment.bytes": "536870912",  # 512 MB
            "cleanup.policy": "delete",
            "log.compaction.enabled": "true",
            "log.compaction.delay.ms": "259200000",
            "fetch.min.bytes": "1",
            "fetch.max.wait.ms": "500",
            "unclean.leader.election.enable": "false",
        },
        "description": "Reminder notifications (created, sent, dismissed)"
    },
    "audit-events": {
        "partitions": 2,
        "replication_factor": 3,
        "config": {
            "retention.ms": "31536000000",  # 365 days (compliance)
            "compression.type": "snappy",
            "min.insync.replicas": "3",
            "segment.ms": "86400000",  # 1 day
            "segment.bytes": "2147483648",  # 2 GB
            "cleanup.policy": "delete",
            "log.compaction.enabled": "true",
            "log.compaction.delay.ms": "2592000000",  # 30 days
            "unclean.leader.election.enable": "false",
        },
        "description": "Audit trail events (compliance and debugging)"
    },
}


class KafkaTopicsInitializer:
    """Initialize Kafka topics for Phase V services"""

    def __init__(self, bootstrap_servers: str):
        """
        Initialize with Kafka broker addresses

        Args:
            bootstrap_servers: Comma-separated list of broker addresses
                             e.g. "localhost:9092" or "kafka:9092"
        """
        self.bootstrap_servers = bootstrap_servers
        self.admin_client = None

    def connect(self) -> bool:
        """Connect to Kafka cluster"""
        try:
            self.admin_client = KafkaAdminClient(
                bootstrap_servers=self.bootstrap_servers,
                request_timeout_ms=5000,
            )
            logger.info(f"Connected to Kafka: {self.bootstrap_servers}")
            return True
        except KafkaError as e:
            logger.error(f"Failed to connect to Kafka: {e}")
            return False

    def disconnect(self) -> None:
        """Disconnect from Kafka"""
        if self.admin_client:
            self.admin_client.close()
            logger.info("Disconnected from Kafka")

    def create_topics(self, force: bool = False) -> bool:
        """
        Create all Phase V topics

        Args:
            force: If True, delete existing topics before creating

        Returns:
            True if successful, False otherwise
        """
        if not self.admin_client:
            logger.error("Not connected to Kafka")
            return False

        try:
            # Get existing topics
            existing_topics = self.admin_client.list_topics()
            logger.info(f"Existing topics: {list(existing_topics.keys())}")

            # Build new topics list
            new_topics = []
            for topic_name, topic_config in TOPICS_CONFIG.items():
                if topic_name in existing_topics and not force:
                    logger.info(f"Topic '{topic_name}' already exists, skipping")
                    continue

                logger.info(f"Creating topic: {topic_name}")
                topic = NewTopic(
                    name=topic_name,
                    num_partitions=topic_config["partitions"],
                    replication_factor=topic_config["replication_factor"],
                    topic_configs=topic_config["config"],
                )
                new_topics.append(topic)

            if not new_topics:
                logger.info("No new topics to create")
                return True

            # Create topics
            result = self.admin_client.create_topics(new_topics, validate_only=False)

            # Check results
            for topic_name, future in result.items():
                try:
                    future.result(timeout_sec=30)
                    logger.info(f"✓ Topic created: {topic_name}")
                except TopicAlreadyExistsError:
                    logger.warning(f"Topic already exists: {topic_name}")
                except Exception as e:
                    logger.error(f"✗ Failed to create topic {topic_name}: {e}")
                    return False

            return True

        except Exception as e:
            logger.error(f"Error creating topics: {e}")
            return False

    def list_topics(self) -> Dict[str, Dict]:
        """List all topics with their configuration"""
        if not self.admin_client:
            logger.error("Not connected to Kafka")
            return {}

        try:
            topics = {}
            topic_list = self.admin_client.list_topics()

            for topic_name in topic_list:
                # Get topic metadata
                metadata = self.admin_client.describe_topics([topic_name])
                topic_info = metadata[topic_name]

                topics[topic_name] = {
                    "partitions": len(topic_info.partitions),
                    "leader_epochs": topic_info.leader_epochs,
                }

            return topics

        except Exception as e:
            logger.error(f"Error listing topics: {e}")
            return {}

    def describe_topic(self, topic_name: str) -> Optional[Dict]:
        """Get detailed information about a topic"""
        if not self.admin_client:
            logger.error("Not connected to Kafka")
            return None

        try:
            # Get topic metadata
            metadata = self.admin_client.describe_topics([topic_name])
            topic_info = metadata.get(topic_name)

            if not topic_info:
                logger.warning(f"Topic not found: {topic_name}")
                return None

            # Get topic configuration
            config_resource = ConfigResource(
                ConfigResourceType.TOPIC,
                topic_name
            )
            configs = self.admin_client.describe_configs(config_resources=[config_resource])

            result = {
                "name": topic_name,
                "partitions": len(topic_info.partitions),
                "replicas": topic_info.partitions[0].replicas if topic_info.partitions else [],
                "config": {
                    k: v for k, v in configs[config_resource].items()
                }
            }

            return result

        except Exception as e:
            logger.error(f"Error describing topic {topic_name}: {e}")
            return None

    def validate_topics(self) -> bool:
        """Validate that all Phase V topics exist"""
        logger.info("Validating Phase V topics...")

        all_exist = True
        for topic_name in TOPICS_CONFIG.keys():
            try:
                topic_info = self.describe_topic(topic_name)
                if topic_info:
                    logger.info(f"✓ {topic_name}: {topic_info['partitions']} partitions")
                else:
                    logger.error(f"✗ {topic_name}: NOT FOUND")
                    all_exist = False
            except Exception as e:
                logger.error(f"✗ Error validating {topic_name}: {e}")
                all_exist = False

        return all_exist

    def delete_topics(self, confirm: bool = False) -> bool:
        """Delete all Phase V topics (dangerous!)"""
        if not confirm:
            logger.warning("Delete confirmation required")
            return False

        if not self.admin_client:
            logger.error("Not connected to Kafka")
            return False

        try:
            topic_names = list(TOPICS_CONFIG.keys())
            logger.warning(f"Deleting topics: {topic_names}")

            result = self.admin_client.delete_topics(topic_names, timeout_ms=30000)

            for topic_name, future in result.items():
                try:
                    future.result(timeout_sec=30)
                    logger.info(f"✓ Topic deleted: {topic_name}")
                except Exception as e:
                    logger.error(f"✗ Failed to delete topic {topic_name}: {e}")
                    return False

            return True

        except Exception as e:
            logger.error(f"Error deleting topics: {e}")
            return False


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(
        description="Initialize Kafka topics for Phase V services"
    )
    parser.add_argument(
        "--brokers",
        default="localhost:9092",
        help="Kafka broker addresses (default: localhost:9092)"
    )
    parser.add_argument(
        "--create",
        action="store_true",
        help="Create topics"
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List existing topics"
    )
    parser.add_argument(
        "--describe",
        type=str,
        help="Describe a specific topic"
    )
    parser.add_argument(
        "--validate",
        action="store_true",
        help="Validate Phase V topics"
    )
    parser.add_argument(
        "--delete",
        action="store_true",
        help="Delete Phase V topics (requires --force)"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Confirm dangerous operations (delete, recreate)"
    )

    args = parser.parse_args()

    initializer = KafkaTopicsInitializer(args.brokers)

    try:
        # Connect to Kafka
        if not initializer.connect():
            return 1

        # Execute requested operation
        if args.create:
            logger.info("Creating Phase V topics...")
            if not initializer.create_topics(force=args.force):
                return 1

        elif args.list:
            logger.info("Listing topics...")
            topics = initializer.list_topics()
            for topic_name, info in topics.items():
                logger.info(f"  {topic_name}: {info['partitions']} partitions")

        elif args.describe:
            logger.info(f"Describing topic: {args.describe}")
            topic_info = initializer.describe_topic(args.describe)
            if topic_info:
                logger.info(f"  Partitions: {topic_info['partitions']}")
                logger.info(f"  Replicas: {topic_info['replicas']}")

        elif args.validate:
            if not initializer.validate_topics():
                return 1

        elif args.delete:
            if not args.force:
                logger.error("--delete requires --force confirmation")
                return 1
            if not initializer.delete_topics(confirm=True):
                return 1

        else:
            parser.print_help()
            return 0

        return 0

    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return 1

    finally:
        initializer.disconnect()


if __name__ == "__main__":
    sys.exit(main())
