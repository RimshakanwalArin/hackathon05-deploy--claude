# [T015-T018] Dapr Package
# Dapr integrations for Phase V Task Service
# - PubSub: Event publishing and subscription (T015)
# - State Store: Distributed state management (T015)
# - Cache: Task caching with TTL and metrics (T018)
# - Invalidation: Event-driven cache invalidation (T018)
# - Recovery: State synchronization and resilience (T018)

from src.dapr.pubsub import (
    DaprPubSubClient,
    Event,
    EventType,
    Topic,
    get_pubsub_client,
    publish_event,
)

from src.dapr.statestore import (
    DaprStateStoreClient,
    StateKeys,
    get_state_client,
)

from src.dapr.cache import (
    TaskCacheRepository,
    CachedItem,
    get_task_cache_repository,
)

from src.dapr.invalidation import (
    CacheInvalidationStrategy,
    CacheRefreshStrategy,
    InvalidationStrategy,
    get_invalidation_strategy,
    get_refresh_strategy,
)

from src.dapr.recovery import (
    StateRecoveryManager,
    RecoveryStrategy,
    SyncResult,
    get_recovery_manager,
)

__all__ = [
    # PubSub
    "DaprPubSubClient",
    "Event",
    "EventType",
    "Topic",
    "get_pubsub_client",
    "publish_event",
    # State Store
    "DaprStateStoreClient",
    "StateKeys",
    "get_state_client",
    # Cache
    "TaskCacheRepository",
    "CachedItem",
    "get_task_cache_repository",
    # Invalidation
    "CacheInvalidationStrategy",
    "CacheRefreshStrategy",
    "InvalidationStrategy",
    "get_invalidation_strategy",
    "get_refresh_strategy",
    # Recovery
    "StateRecoveryManager",
    "RecoveryStrategy",
    "SyncResult",
    "get_recovery_manager",
]
