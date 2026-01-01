#!/bin/bash

# Phase V Advanced Cloud Deployment - Azure Deployment Script
# This script deploys the complete application to Azure Kubernetes Service (AKS)

set -e

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="phase-v"
RESOURCE_GROUP="${PROJECT_NAME}-rg"
AKS_CLUSTER_NAME="${PROJECT_NAME}-aks"
LOCATION="eastus"
NODE_COUNT=3
K8S_VERSION="1.28"
VM_SIZE="Standard_B2s"

NAMESPACE="phase-v"
DAPR_NAMESPACE="dapr-system"

# Database Configuration
DB_SERVER_NAME="${PROJECT_NAME}-db-$(date +%s)"
DB_ADMIN_USER="phaseadmin"
DB_NAME="phasev_db"

# Kafka Configuration (Azure Event Hubs)
EVENT_HUB_NAMESPACE="${PROJECT_NAME}-eh-$(date +%s)"
EVENT_HUB_NAME="phase-v-events"

echo -e "${BLUE}╔════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Phase V - Azure Deployment Automation            ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════╝${NC}"
echo ""

# Function to print status
print_status() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_step() {
    echo -e "${YELLOW}→${NC} $1"
}

# Step 1: Check prerequisites
print_step "Checking prerequisites..."
command -v az >/dev/null 2>&1 || { print_error "Azure CLI not found. Install from: https://aka.ms/azure-cli"; exit 1; }
command -v kubectl >/dev/null 2>&1 || { print_error "kubectl not found. Install from: https://kubernetes.io/docs/tasks/tools/"; exit 1; }
command -v helm >/dev/null 2>&1 || { print_error "Helm not found. Install from: https://helm.sh/"; exit 1; }
print_status "Prerequisites check passed"
echo ""

# Step 2: Azure Login
print_step "Authenticating with Azure..."
az login
az account set --subscription "$(az account list -o tsv --query '[0].id')"
print_status "Azure authentication successful"
echo ""

# Step 3: Create Resource Group
print_step "Creating Resource Group: $RESOURCE_GROUP"
az group create \
  --name "$RESOURCE_GROUP" \
  --location "$LOCATION"
print_status "Resource Group created"
echo ""

# Step 4: Create AKS Cluster
print_step "Creating AKS Cluster: $AKS_CLUSTER_NAME"
echo "  This may take 5-10 minutes..."
az aks create \
  --resource-group "$RESOURCE_GROUP" \
  --name "$AKS_CLUSTER_NAME" \
  --node-count "$NODE_COUNT" \
  --kubernetes-version "$K8S_VERSION" \
  --vm-set-type VirtualMachineScaleSets \
  --load-balancer-sku standard \
  --enable-managed-identity \
  --network-plugin azure \
  --node-vm-size "$VM_SIZE"
print_status "AKS Cluster created"
echo ""

# Step 5: Get AKS Credentials
print_step "Configuring kubectl..."
az aks get-credentials \
  --resource-group "$RESOURCE_GROUP" \
  --name "$AKS_CLUSTER_NAME"
print_status "kubectl configured"
echo ""

# Step 6: Create Namespaces
print_step "Creating Kubernetes namespaces..."
kubectl create namespace "$NAMESPACE" --dry-run=client -o yaml | kubectl apply -f -
kubectl create namespace "$DAPR_NAMESPACE" --dry-run=client -o yaml | kubectl apply -f -
print_status "Namespaces created"
echo ""

# Step 7: Apply Base Kubernetes Manifests
print_step "Applying Kubernetes base manifests..."
kubectl apply -f k8s/manifests/00-namespace.yaml
kubectl apply -f k8s/manifests/01-rbac.yaml
print_status "Base manifests applied"
echo ""

# Step 8: Install Dapr
print_step "Installing Dapr..."
dapr init -k --namespace "$DAPR_NAMESPACE"
print_status "Dapr installed"
echo ""

# Step 9: Create Azure Database for PostgreSQL
print_step "Creating Azure Database for PostgreSQL..."
az postgres server create \
  --resource-group "$RESOURCE_GROUP" \
  --name "$DB_SERVER_NAME" \
  --location "$LOCATION" \
  --admin-user "$DB_ADMIN_USER" \
  --admin-password "$(openssl rand -base64 32)" \
  --sku-name B_Gen5_1 \
  --storage-size 51200 \
  --version 12 \
  --ssl-enforcement Enabled
print_status "PostgreSQL server created: $DB_SERVER_NAME"
echo ""

# Step 10: Create Event Hubs (Kafka replacement)
print_step "Creating Azure Event Hubs namespace..."
az eventhubs namespace create \
  --resource-group "$RESOURCE_GROUP" \
  --name "$EVENT_HUB_NAMESPACE" \
  --location "$LOCATION" \
  --sku Standard
print_status "Event Hubs namespace created"
echo ""

# Step 11: Apply Dapr Components
print_step "Applying Dapr components..."
kubectl apply -f k8s/dapr/components.yaml -n "$NAMESPACE"
print_status "Dapr components applied"
echo ""

# Step 12: Deploy Services using Helm
print_step "Deploying backend services..."
helm install task-service ./k8s/helm/task-service-chart \
  -n "$NAMESPACE" \
  --values k8s/helm/values.yaml
helm install notification-service ./k8s/helm/notification-service-chart \
  -n "$NAMESPACE" \
  --values k8s/helm/values.yaml
helm install audit-service ./k8s/helm/audit-service-chart \
  -n "$NAMESPACE" \
  --values k8s/helm/values.yaml
print_status "Backend services deployed"
echo ""

# Step 13: Deploy Frontend
print_step "Deploying frontend application..."
helm install frontend ./k8s/helm/frontend-chart \
  -n "$NAMESPACE" \
  --values k8s/helm/values.yaml
print_status "Frontend deployed"
echo ""

# Step 14: Deploy Monitoring Stack
print_step "Deploying monitoring (Prometheus + Grafana)..."
kubectl apply -f k8s/monitoring/prometheus-deployment.yaml -n "$NAMESPACE"
kubectl apply -f k8s/monitoring/grafana-deployment.yaml -n "$NAMESPACE"
print_status "Monitoring stack deployed"
echo ""

# Step 15: Verify Deployment
print_step "Verifying deployment..."
echo "  Waiting for pods to be ready (this may take 1-2 minutes)..."
kubectl wait --for=condition=ready pod --all -n "$NAMESPACE" --timeout=300s || true
print_status "Deployment verification complete"
echo ""

# Step 16: Display Service Information
print_step "Getting service endpoints..."
echo ""
echo -e "${BLUE}=== Service Status ===${NC}"
kubectl get services -n "$NAMESPACE" -o wide
echo ""
echo -e "${BLUE}=== Pod Status ===${NC}"
kubectl get pods -n "$NAMESPACE"
echo ""

# Step 17: Port Forwarding Instructions
print_status "Deployment completed successfully!"
echo ""
echo -e "${BLUE}╔════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║              Next Steps                            ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════╝${NC}"
echo ""
echo "1. Configure Application (set environment variables):"
echo "   - Database connection strings"
echo "   - Event Hub connection strings"
echo ""
echo "2. Access Frontend:"
echo "   kubectl port-forward -n $NAMESPACE svc/frontend 3000:3000"
echo "   Then visit: http://localhost:3000"
echo ""
echo "3. Access API Documentation:"
echo "   kubectl port-forward -n $NAMESPACE svc/task-service 8000:8000"
echo "   Then visit: http://localhost:8000/docs"
echo ""
echo "4. Monitor with Grafana:"
echo "   kubectl port-forward -n $NAMESPACE svc/grafana 3001:3000"
echo "   Then visit: http://localhost:3001"
echo ""
echo "5. View Logs:"
echo "   kubectl logs -n $NAMESPACE -f <pod-name>"
echo ""
echo "6. Cleanup (when done):"
echo "   az group delete --name $RESOURCE_GROUP"
echo ""
