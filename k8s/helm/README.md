# Helm Charts - Phase V Advanced Cloud Deployment

Kubernetes Helm charts for deploying Phase V microservices and frontend.

## Charts

- **task-service-chart** - Task CRUD and recurring pattern management
- **notification-service-chart** - Reminder scheduling and delivery
- **audit-service-chart** - Immutable event logging and compliance
- **frontend-chart** - Next.js React application

## Prerequisites

- Kubernetes 1.28+
- Helm 3.0+
- Dapr 1.13.0+ (for sidecar injection)
- PostgreSQL (external or in-cluster)
- Kafka (external or in-cluster)

## Quick Start

### 1. Deploy Single Service

```bash
# Deploy task-service with default values
helm install task-service ./task-service-chart -n phase-v

# Deploy with custom values
helm install task-service ./task-service-chart -n phase-v \
  -f custom-values.yaml

# Upgrade release
helm upgrade task-service ./task-service-chart -n phase-v
```

### 2. Deploy All Services

```bash
# Create values file for all services
cat > all-services.yaml <<EOF
taskService:
  enabled: true
notificationService:
  enabled: true
auditService:
  enabled: true
frontend:
  enabled: true
EOF

# Deploy all services
helm install phase-v ./values.yaml -n phase-v \
  -f all-services.yaml
```

### 3. Customize Values

Create a `custom-values.yaml` for your environment:

```yaml
replicaCount: 3

image:
  repository: your-registry/task-service
  tag: 1.0.0

resources:
  limits:
    cpu: 1000m
    memory: 1Gi
  requests:
    cpu: 500m
    memory: 512Mi

autoscaling:
  minReplicas: 2
  maxReplicas: 10
  targetCPUUtilizationPercentage: 70

database:
  host: postgres.example.com
  port: 5432
```

## Chart Structure

Each service chart includes:

```
service-chart/
├── Chart.yaml              # Chart metadata
├── values.yaml             # Default values
├── templates/
│   ├── deployment.yaml     # Kubernetes Deployment
│   ├── service.yaml        # Kubernetes Service
│   ├── _helpers.tpl        # Template helpers
│   └── ...other templates
└── README.md               # Chart documentation
```

## Dapr Integration

All charts are configured for Dapr sidecar injection:

```yaml
podAnnotations:
  dapr.io/enabled: "true"
  dapr.io/app-id: "task-service"
  dapr.io/app-port: "8001"
```

Ensure Dapr is installed on your cluster:

```bash
dapr init -k --namespace dapr-system
```

## Common Customizations

### Change Resource Limits

```bash
helm install task-service ./task-service-chart -n phase-v \
  --set resources.limits.cpu=2000m \
  --set resources.limits.memory=2Gi
```

### Enable Ingress

```bash
helm install task-service ./task-service-chart -n phase-v \
  --set ingress.enabled=true \
  --set ingress.hosts[0].host=task-service.example.com
```

### Scale Replicas

```bash
helm upgrade task-service ./task-service-chart -n phase-v \
  --set replicaCount=5
```

### Configure Autoscaling

```bash
helm install task-service ./task-service-chart -n phase-v \
  --set autoscaling.enabled=true \
  --set autoscaling.minReplicas=2 \
  --set autoscaling.maxReplicas=10
```

## Management

### List Releases

```bash
helm list -n phase-v
```

### Get Release Values

```bash
helm get values task-service -n phase-v
```

### View Template Output (dry-run)

```bash
helm template task-service ./task-service-chart -n phase-v
```

### Test Render with Custom Values

```bash
helm template task-service ./task-service-chart -n phase-v \
  -f custom-values.yaml
```

### Upgrade Release

```bash
helm upgrade task-service ./task-service-chart -n phase-v \
  --reuse-values
```

### Rollback to Previous Release

```bash
helm rollback task-service -n phase-v
```

### Delete Release

```bash
helm uninstall task-service -n phase-v
```

## Troubleshooting

### Check Deployment Status

```bash
kubectl describe deployment task-service -n phase-v
kubectl logs -f deployment/task-service -n phase-v
```

### Validate Chart

```bash
helm lint ./task-service-chart
```

### Debug Chart Rendering

```bash
helm template --debug task-service ./task-service-chart -n phase-v
```

### Get Rendered YAML

```bash
helm template task-service ./task-service-chart -n phase-v > rendered.yaml
kubectl apply -f rendered.yaml --dry-run=client
```

## Values Reference

### Common Values (All Charts)

```yaml
replicaCount: 1
nameOverride: ""
fullnameOverride: ""

image:
  repository: phase-v/service-name
  pullPolicy: IfNotPresent
  tag: "0.1.0"

serviceAccount:
  create: true
  name: "phase-v-app"

resources:
  limits:
    cpu: 500m
    memory: 512Mi
  requests:
    cpu: 250m
    memory: 256Mi

autoscaling:
  enabled: true
  minReplicas: 1
  maxReplicas: 3
  targetCPUUtilizationPercentage: 80

livenessProbe:
  httpGet:
    path: /health
    port: 8001
  initialDelaySeconds: 30
  periodSeconds: 10

readinessProbe:
  httpGet:
    path: /ready
    port: 8001
  initialDelaySeconds: 10
  periodSeconds: 5
```

## Production Considerations

### Security

- Enable RBAC (default)
- Use network policies
- Implement Pod Security Policies
- Use private container registries
- Manage secrets securely

```yaml
# Example: imagePullSecrets
imagePullSecrets:
  - name: regcred
```

### High Availability

```yaml
replicaCount: 3
autoscaling:
  minReplicas: 3
  maxReplicas: 10
affinity:
  podAntiAffinity:
    preferredDuringSchedulingIgnoredDuringExecution:
    - weight: 100
      podAffinityTerm:
        labelSelector:
          matchExpressions:
          - key: app
            operator: In
            values:
            - task-service
        topologyKey: kubernetes.io/hostname
```

### Observability

- Configure liveness/readiness probes
- Enable Prometheus metrics
- Set up proper logging
- Configure distributed tracing

```yaml
livenessProbe:
  httpGet:
    path: /health
    port: 8001
  initialDelaySeconds: 30
  failureThreshold: 3

readinessProbe:
  httpGet:
    path: /ready
    port: 8001
  initialDelaySeconds: 10
  failureThreshold: 3
```

## See Also

- [Helm Documentation](https://helm.sh/docs/)
- [Helm Chart Best Practices](https://helm.sh/docs/chart_best_practices/)
- [Kubernetes Deployment Best Practices](https://kubernetes.io/docs/concepts/configuration/overview/)
