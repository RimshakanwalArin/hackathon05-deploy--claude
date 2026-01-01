# Phase V - Azure Deployment Guide

Complete guide to deploy Phase V Advanced Cloud Deployment to Azure Kubernetes Service (AKS).

## 📋 Prerequisites

### Required Software
- **Azure CLI**: https://aka.ms/azure-cli
- **kubectl**: https://kubernetes.io/docs/tasks/tools/
- **Helm 3**: https://helm.sh/docs/intro/install/
- **Dapr CLI**: https://docs.dapr.io/getting-started/install-dapr-cli/
- **Docker** (optional, for building images): https://www.docker.com/

### Azure Account
- Active Azure subscription
- Sufficient quota for:
  - 3 nodes in AKS (Standard_B2s VMs)
  - Azure Database for PostgreSQL
  - Azure Event Hubs
  - Public IP addresses

### Local Prerequisites
- At least 4GB free disk space
- Internet connection
- Administrator/sudo access on your machine

---

## 🚀 Quick Deployment (Automated)

### For Windows Users:
```batch
cd scripts
deploy-to-azure.bat
```

### For Linux/macOS/WSL Users:
```bash
cd scripts
chmod +x deploy-to-azure.sh
./deploy-to-azure.sh
```

The script will:
1. ✅ Check all prerequisites
2. ✅ Authenticate with Azure
3. ✅ Create Resource Group
4. ✅ Create AKS Cluster (5-10 minutes)
5. ✅ Create PostgreSQL Database
6. ✅ Create Event Hubs (Kafka replacement)
7. ✅ Install Dapr
8. ✅ Deploy all services
9. ✅ Deploy frontend
10. ✅ Install monitoring stack

---

## 🔧 Manual Step-by-Step Deployment

### Step 1: Authenticate with Azure

```bash
# Login to Azure
az login

# Set your subscription (optional)
az account set --subscription "YOUR_SUBSCRIPTION_ID"

# Verify authentication
az account show
```

### Step 2: Create Azure Resources

```bash
# Set variables
export PROJECT_NAME=phase-v
export RESOURCE_GROUP=${PROJECT_NAME}-rg
export AKS_CLUSTER_NAME=${PROJECT_NAME}-aks
export LOCATION=eastus

# Create Resource Group
az group create \
  --name $RESOURCE_GROUP \
  --location $LOCATION

# Create AKS Cluster
az aks create \
  --resource-group $RESOURCE_GROUP \
  --name $AKS_CLUSTER_NAME \
  --node-count 3 \
  --kubernetes-version 1.28 \
  --vm-set-type VirtualMachineScaleSets \
  --load-balancer-sku standard \
  --enable-managed-identity \
  --network-plugin azure
```

**Duration:** 5-10 minutes

### Step 3: Configure kubectl

```bash
# Get cluster credentials
az aks get-credentials \
  --resource-group $RESOURCE_GROUP \
  --name $AKS_CLUSTER_NAME

# Verify connection
kubectl cluster-info
kubectl get nodes
```

### Step 4: Create Kubernetes Namespaces

```bash
# Create project namespace
kubectl create namespace phase-v

# Create Dapr system namespace
kubectl create namespace dapr-system

# Apply base manifests
kubectl apply -f k8s/manifests/00-namespace.yaml
kubectl apply -f k8s/manifests/01-rbac.yaml
```

### Step 5: Install Dapr

```bash
# Initialize Dapr on cluster
dapr init -k --namespace dapr-system

# Verify installation
dapr status -k
kubectl get pods -n dapr-system
```

### Step 6: Create Azure Database for PostgreSQL

```bash
# Create PostgreSQL server
DB_SERVER_NAME="phase-v-db-$(date +%s)"
DB_ADMIN_USER="phaseadmin"

az postgres server create \
  --resource-group $RESOURCE_GROUP \
  --name $DB_SERVER_NAME \
  --location $LOCATION \
  --admin-user $DB_ADMIN_USER \
  --admin-password "$(openssl rand -base64 32)" \
  --sku-name B_Gen5_1 \
  --storage-size 51200 \
  --version 12 \
  --ssl-enforcement Enabled

# Get connection string
az postgres server show-connection-string \
  --server-name $DB_SERVER_NAME \
  --admin-user $DB_ADMIN_USER
```

### Step 7: Create Azure Event Hubs (Kafka Replacement)

```bash
# Create Event Hubs namespace
EH_NAMESPACE="phase-v-eh-$(date +%s)"

az eventhubs namespace create \
  --resource-group $RESOURCE_GROUP \
  --name $EH_NAMESPACE \
  --location $LOCATION \
  --sku Standard

# Create event hub
az eventhubs eventhub create \
  --name phase-v-events \
  --namespace-name $EH_NAMESPACE \
  --resource-group $RESOURCE_GROUP

# Get connection string
az eventhubs namespace authorization-rule keys list \
  --namespace-name $EH_NAMESPACE \
  --name RootManageSharedAccessKey \
  --resource-group $RESOURCE_GROUP
```

### Step 8: Configure Dapr Components

Update `k8s/dapr/components.yaml` with:
- PostgreSQL connection string
- Event Hubs connection string

```yaml
# Example for PostgreSQL state component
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

### Step 9: Create Kubernetes Secrets

```bash
# PostgreSQL secret
kubectl create secret generic postgres-secret \
  --from-literal=connection-string='your-connection-string' \
  -n phase-v

# Event Hubs secret
kubectl create secret generic eventhubs-secret \
  --from-literal=connection-string='your-connection-string' \
  -n phase-v
```

### Step 10: Apply Dapr Components

```bash
kubectl apply -f k8s/dapr/components.yaml -n phase-v
kubectl get components -n phase-v
```

### Step 11: Deploy Services using Helm

```bash
# Update Helm values with your Azure resources
vi k8s/helm/values.yaml

# Deploy task service
helm install task-service ./k8s/helm/task-service-chart \
  -n phase-v \
  --values k8s/helm/values.yaml

# Deploy notification service
helm install notification-service ./k8s/helm/notification-service-chart \
  -n phase-v \
  --values k8s/helm/values.yaml

# Deploy audit service
helm install audit-service ./k8s/helm/audit-service-chart \
  -n phase-v \
  --values k8s/helm/values.yaml

# Deploy frontend
helm install frontend ./k8s/helm/frontend-chart \
  -n phase-v \
  --values k8s/helm/values.yaml

# Verify deployments
helm list -n phase-v
kubectl get deployments -n phase-v
```

### Step 12: Deploy Monitoring Stack

```bash
# Prometheus
kubectl apply -f k8s/monitoring/prometheus-deployment.yaml -n phase-v

# Grafana
kubectl apply -f k8s/monitoring/grafana-deployment.yaml -n phase-v

# Verify
kubectl get pods -n phase-v | grep -E "prometheus|grafana"
```

### Step 13: Wait for All Pods to be Ready

```bash
kubectl wait --for=condition=ready pod --all \
  -n phase-v \
  --timeout=300s

kubectl get pods -n phase-v
```

---

## 📱 Accessing Your Application

### 1. Access Frontend

```bash
# Forward frontend service
kubectl port-forward -n phase-v svc/frontend 3000:3000

# Visit: http://localhost:3000
```

### 2. Access Backend API

```bash
# Forward task service
kubectl port-forward -n phase-v svc/task-service 8000:8000

# API Docs: http://localhost:8000/docs
# ReDoc: http://localhost:8000/redoc
```

### 3. Access Grafana Monitoring

```bash
# Forward Grafana
kubectl port-forward -n phase-v svc/grafana 3001:3000

# Visit: http://localhost:3001
# Default login: admin / admin
```

### 4. View Logs

```bash
# View logs from a pod
kubectl logs -n phase-v [pod-name]

# Follow logs in real-time
kubectl logs -n phase-v [pod-name] -f

# View logs from all pods
kubectl logs -n phase-v -f --all-containers=true
```

---

## 🌐 Production Setup (Optional)

### Configure DNS and Ingress

```bash
# Install NGINX Ingress Controller
helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
helm install ingress-nginx ingress-nginx/ingress-nginx \
  --namespace ingress-nginx \
  --create-namespace

# Install cert-manager for SSL/TLS
helm repo add jetstack https://charts.jetstack.io
helm install cert-manager jetstack/cert-manager \
  --namespace cert-manager \
  --create-namespace \
  --set installCRDs=true
```

### Configure External DNS

```bash
# Install external-dns
helm repo add bitnami https://charts.bitnami.com/bitnami
helm install external-dns bitnami/external-dns \
  --namespace external-dns \
  --create-namespace \
  --set provider=azure \
  --set azure.resourceGroup=$RESOURCE_GROUP
```

---

## 🧪 Testing

### Health Checks

```bash
# Check cluster health
kubectl cluster-info
kubectl get nodes -o wide

# Check service health
kubectl get pods -n phase-v -o wide
kubectl get svc -n phase-v

# Check Dapr
dapr status -k
kubectl get components -n phase-v
```

### Application Tests

```bash
# Forward API
kubectl port-forward -n phase-v svc/task-service 8000:8000

# Test health endpoint
curl http://localhost:8000/health

# Test with Swagger
# Visit: http://localhost:8000/docs
```

---

## 📊 Monitoring

### View Metrics

```bash
# Prometheus endpoint (port-forward)
kubectl port-forward -n phase-v svc/prometheus 9090:9090

# Visit: http://localhost:9090
```

### View Logs with Stern

```bash
# Install stern
brew install stern  # macOS

# View logs for all services
stern . -n phase-v

# View logs for specific service
stern task-service -n phase-v
```

---

## 🔧 Troubleshooting

### Issue: Pods Not Starting

```bash
# Describe pod for events
kubectl describe pod -n phase-v [pod-name]

# Check logs
kubectl logs -n phase-v [pod-name]

# Check events
kubectl get events -n phase-v --sort-by='.lastTimestamp'
```

### Issue: Service Not Accessible

```bash
# Check service status
kubectl get svc -n phase-v

# Check endpoints
kubectl get endpoints -n phase-v

# Test connectivity
kubectl run -it --image=curlimages/curl debug --rm -- sh
# Inside pod: curl http://task-service:8000/health
```

### Issue: Dapr Not Working

```bash
# Check Dapr sidecars
kubectl get pods -n phase-v -o jsonpath='{.items[*].spec.containers[*].name}'

# Check Dapr control plane
kubectl get pods -n dapr-system

# Check components
kubectl get components -n phase-v

# Check Dapr status
dapr status -k
```

### Issue: Database Connection Failed

```bash
# Verify secret exists
kubectl get secret -n phase-v postgres-secret

# Check secret content
kubectl get secret -n phase-v postgres-secret -o jsonpath='{.data}'

# Test connection from pod
kubectl run -it --image=postgres debug --rm -- psql
# Inside pod: psql your_connection_string
```

---

## 🧹 Cleanup

### Delete Individual Resources

```bash
# Delete services
helm uninstall task-service -n phase-v
helm uninstall notification-service -n phase-v
helm uninstall audit-service -n phase-v
helm uninstall frontend -n phase-v

# Delete namespace
kubectl delete namespace phase-v
```

### Delete Entire Resource Group

```bash
az group delete --name $RESOURCE_GROUP
```

⚠️ **Warning:** This will delete ALL resources including:
- AKS Cluster
- PostgreSQL Database
- Event Hubs
- Storage accounts
- Public IPs

---

## 📚 Additional Resources

- [Azure Kubernetes Service (AKS)](https://docs.microsoft.com/en-us/azure/aks/)
- [Azure Database for PostgreSQL](https://docs.microsoft.com/en-us/azure/postgresql/)
- [Azure Event Hubs](https://docs.microsoft.com/en-us/azure/event-hubs/)
- [Dapr Documentation](https://docs.dapr.io/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [Helm Documentation](https://helm.sh/docs/)

---

## 📞 Support

For issues:
1. Check logs: `kubectl logs -n phase-v [pod-name]`
2. Describe pod: `kubectl describe pod -n phase-v [pod-name]`
3. Check events: `kubectl get events -n phase-v`
4. Review Dapr: `dapr status -k`

---

**Last Updated:** 2026-01-01
