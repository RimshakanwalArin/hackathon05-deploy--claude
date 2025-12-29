# Kubernetes Infrastructure

Phase V Advanced Cloud Deployment - Kubernetes configuration for Minikube (local) and cloud platforms (AKS, GKE, OKE).

## Structure

```
k8s/
├── dapr/                    # Dapr components and configurations
│   └── components.yaml      # Kafka Pub/Sub, PostgreSQL State, etc.
├── helm/                    # Helm charts for services
│   ├── task-service-chart/
│   ├── notification-service-chart/
│   ├── audit-service-chart/
│   ├── frontend-chart/
│   └── values.yaml
├── manifests/               # Kubernetes base manifests
│   ├── 00-namespace.yaml    # Namespace, NetworkPolicy, ResourceQuota
│   └── 01-rbac.yaml         # ServiceAccounts, Roles, RoleBindings
├── monitoring/              # Prometheus, Grafana configuration
├── minikube/                # Minikube-specific setup
│   ├── setup.sh
│   ├── cleanup.sh
│   └── README.md
└── README.md                # This file
```

## Local Development: Minikube

### Prerequisites

```bash
# Install Minikube
brew install minikube        # macOS with Homebrew
# or download from: https://minikube.sigs.k8s.io/docs/start/

# Install kubectl
brew install kubectl         # macOS
# or download from: https://kubernetes.io/docs/tasks/tools/

# Install Dapr CLI
brew install dapr            # macOS
# or download from: https://docs.dapr.io/getting-started/install-dapr-cli/
```

### Setup

```bash
# Make scripts executable
chmod +x k8s/minikube/*.sh

# Start Minikube (creates cluster with 8GB RAM, 4 CPUs)
./k8s/minikube/setup.sh

# Initialize Dapr on the cluster
dapr init -k

# Apply base Kubernetes manifests
kubectl apply -f k8s/manifests/

# Apply Dapr components
kubectl apply -f k8s/dapr/components.yaml
```

### Verify Installation

```bash
# Check cluster status
kubectl cluster-info

# View nodes
kubectl get nodes -o wide

# Check Dapr installation
dapr status -k

# List pods in phase-v namespace
kubectl get pods -n phase-v

# View Dapr components
kubectl get components -n phase-v
```

### Deploy a Service (Phase 2+)

```bash
# Deploy using Helm
helm install task-service ./k8s/helm/task-service-chart -n phase-v

# Or deploy using manifests
kubectl apply -f k8s/manifests/services/task-service.yaml

# View deployment status
kubectl get deployments -n phase-v
kubectl get pods -n phase-v
```

### Port Forwarding (Development)

```bash
# Forward task service
kubectl port-forward -n phase-v svc/task-service 8001:8001

# Forward notification service
kubectl port-forward -n phase-v svc/notification-service 8002:8002

# Forward audit service
kubectl port-forward -n phase-v svc/audit-service 8003:8003

# Forward frontend
kubectl port-forward -n phase-v svc/frontend 3000:3000
```

### View Logs

```bash
# View logs from a specific pod
kubectl logs -n phase-v [pod-name]

# Follow logs in real-time
kubectl logs -n phase-v [pod-name] -f

# View logs from all pods in phase-v
kubectl logs -n phase-v -f --all-containers=true -l app=phase-v

# View Dapr sidecar logs
kubectl logs -n phase-v [pod-name] -c daprd
```

### Dashboard

```bash
# Start Minikube dashboard (opens in browser)
minikube dashboard

# Alternative: kubectl proxy
kubectl proxy
# Then visit: http://localhost:8001/api/v1/namespaces/kubernetes-dashboard/services/https:kubernetes-dashboard:/proxy/
```

### Cleanup

```bash
# Delete all deployments in phase-v
kubectl delete all -n phase-v

# Delete namespace
kubectl delete namespace phase-v

# Stop Minikube
minikube stop

# Delete Minikube cluster
./k8s/minikube/cleanup.sh
```

## Cloud Deployment: AKS, GKE, OKE

### Common Steps

1. **Create Kubernetes cluster** on your cloud provider (1.28+)
2. **Install Dapr**:
   ```bash
   dapr init -k --namespace dapr-system
   ```
3. **Create phase-v namespace**:
   ```bash
   kubectl apply -f k8s/manifests/00-namespace.yaml
   ```
4. **Apply RBAC**:
   ```bash
   kubectl apply -f k8s/manifests/01-rbac.yaml
   ```
5. **Install external Kafka** (AWS MSK, Confluent Cloud, etc.)
6. **Install external PostgreSQL** (AWS RDS, Cloud SQL, etc.)
7. **Configure Dapr components** with cloud credentials:
   ```bash
   kubectl apply -f k8s/dapr/components.yaml
   # Update with actual cloud service endpoints
   ```
8. **Deploy services** using Helm:
   ```bash
   helm install task-service ./k8s/helm/task-service-chart -n phase-v
   ```

### Azure Kubernetes Service (AKS)

```bash
# Create resource group
az group create --name phase-v-rg --location eastus

# Create AKS cluster
az aks create \
  --resource-group phase-v-rg \
  --name phase-v-aks \
  --node-count 3 \
  --kubernetes-version 1.28 \
  --vm-set-type VirtualMachineScaleSets

# Get kubeconfig
az aks get-credentials --resource-group phase-v-rg --name phase-v-aks

# Install Dapr
dapr init -k --namespace dapr-system
```

### Google Kubernetes Engine (GKE)

```bash
# Create GKE cluster
gcloud container clusters create phase-v-gke \
  --zone us-central1-a \
  --num-nodes 3 \
  --cluster-version 1.28

# Get kubeconfig
gcloud container clusters get-credentials phase-v-gke --zone us-central1-a

# Install Dapr
dapr init -k --namespace dapr-system
```

### Oracle Kubernetes Engine (OKE)

```bash
# Use OCI Console to create cluster or:
oci ce cluster create \
  --name phase-v-oke \
  --kubernetes-version v1.28

# Get kubeconfig
oci ce cluster create-kubeconfig --cluster-id <cluster-id> --file $HOME/.kube/config
```

## Dapr Component Configuration

### Kafka (Pub/Sub)

```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kafka-pubsub
spec:
  type: pubsub.kafka
  metadata:
  - name: brokers
    value: "kafka-broker:9092"
  - name: consumerGroup
    value: "phase-v"
```

For cloud:
```yaml
- name: brokers
  value: "kafka-broker.example.com:9092"
- name: authType
  value: "sasl"
- name: saslUsername
  secretKeyRef:
    name: kafka-secret
    key: username
- name: saslPassword
  secretKeyRef:
    name: kafka-secret
    key: password
```

### PostgreSQL (State)

```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: postgres-state
spec:
  type: state.postgresql
  metadata:
  - name: connectionString
    secretKeyRef:
      name: postgres-secret
      key: connection-string
```

For cloud:
```bash
# Create secret with connection string
kubectl create secret generic postgres-secret \
  --from-literal=connection-string='user=phase_v password=xxx host=db.example.com port=5432 dbname=phase_v'
```

## Helm Charts

See [Helm Charts README](helm/README.md) for:
- Creating new charts
- Customizing values
- Deploying services
- Managing releases

## Troubleshooting

### Dapr Not Communicating

```bash
# Check Dapr sidecars are injected
kubectl get pods -n phase-v -o jsonpath='{.items[*].spec.containers[*].name}'

# Verify Dapr control plane
kubectl get pods -n dapr-system

# Check component status
kubectl get components -n phase-v -o wide
```

### Pod Crashes

```bash
# Describe pod for events
kubectl describe pod -n phase-v [pod-name]

# View logs
kubectl logs -n phase-v [pod-name]

# Restart pod
kubectl delete pod -n phase-v [pod-name]
```

### Service Connectivity

```bash
# Test connectivity between pods
kubectl run -it --image=curlimages/curl debug --rm -- sh
# Inside pod:
curl http://task-service:8001/health
```

## See Also

- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [Dapr Documentation](https://docs.dapr.io/)
- [Dapr Kubernetes](https://docs.dapr.io/concepts/dapr-services-ecosystem/#dapr-on-kubernetes)
- [kubectl Cheat Sheet](https://kubernetes.io/docs/reference/kubectl/cheatsheet/)
