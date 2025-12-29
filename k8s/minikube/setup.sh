#!/bin/bash

# Phase V Advanced Cloud Deployment
# Minikube Setup Script
# Initializes Kubernetes cluster with Dapr support

set -e

MINIKUBE_VERSION=${MINIKUBE_VERSION:-latest}
KUBERNETES_VERSION=${KUBERNETES_VERSION:-v1.28}
MEMORY=${MEMORY:-8192}
CPUS=${CPUS:-4}
DRIVER=${DRIVER:-docker}
NAMESPACE=${NAMESPACE:-phase-v}

echo "========================================"
echo "Phase V Advanced Cloud Deployment"
echo "Minikube Kubernetes Setup"
echo "========================================"
echo ""
echo "Configuration:"
echo "  Kubernetes Version: $KUBERNETES_VERSION"
echo "  Memory: ${MEMORY}MB"
echo "  CPUs: $CPUS"
echo "  Driver: $DRIVER"
echo "  Namespace: $NAMESPACE"
echo ""

# Check for minikube
if ! command -v minikube &> /dev/null; then
    echo "ERROR: minikube is not installed"
    echo "Install from: https://minikube.sigs.k8s.io/docs/start/"
    exit 1
fi

# Check for kubectl
if ! command -v kubectl &> /dev/null; then
    echo "ERROR: kubectl is not installed"
    echo "Install from: https://kubernetes.io/docs/tasks/tools/"
    exit 1
fi

# Start Minikube
echo "Starting Minikube cluster..."
minikube start \
    --kubernetes-version=$KUBERNETES_VERSION \
    --memory=$MEMORY \
    --cpus=$CPUS \
    --driver=$DRIVER \
    --addons=metrics-server \
    --addons=ingress \
    --addons=dashboard

echo "Waiting for Minikube to be ready..."
kubectl wait --for=condition=Ready nodes --all --timeout=300s

# Enable Dapr addon (if available)
echo "Checking for Dapr addon..."
minikube addons list | grep -i dapr && \
    minikube addons enable dapr && \
    echo "✓ Dapr addon enabled" || \
    echo "⚠️  Dapr addon not available, will install manually"

# Create namespace
echo ""
echo "Creating namespace: $NAMESPACE"
kubectl create namespace $NAMESPACE --dry-run=client -o yaml | kubectl apply -f -

# Create RBAC roles
echo "Setting up RBAC..."
kubectl apply -f - <<EOF
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: phase-v-admin
rules:
- apiGroups: ["*"]
  resources: ["*"]
  verbs: ["*"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: phase-v-admin-binding
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: phase-v-admin
subjects:
- kind: ServiceAccount
  name: default
  namespace: $NAMESPACE
EOF

# Label nodes for workload placement
echo "Labeling nodes..."
kubectl label nodes --all workload-type=general --overwrite

# Create ConfigMap for Dapr components
echo "Creating Dapr components ConfigMap..."
kubectl apply -f - <<EOF
apiVersion: v1
kind: ConfigMap
metadata:
  name: dapr-components
  namespace: $NAMESPACE
data:
  pubsub.yaml: |
    apiVersion: dapr.io/v1alpha1
    kind: Component
    metadata:
      name: kafka-pubsub
    spec:
      type: pubsub.kafka
      version: v1
      metadata:
      - name: brokers
        value: "kafka:9092"
  state.yaml: |
    apiVersion: dapr.io/v1alpha1
    kind: Component
    metadata:
      name: postgres-state
    spec:
      type: state.postgresql
      version: v1
      metadata:
      - name: connectionString
        secretKeyRef:
          name: postgres-secret
          key: connection-string
EOF

# Create storage class
echo "Creating storage classes..."
kubectl apply -f - <<EOF
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: phase-v-storage
provisioner: k8s.io/minikube-hostpath
allowVolumeExpansion: true
reclaimPolicy: Delete
volumeBindingMode: Immediate
EOF

# Get Minikube IP
MINIKUBE_IP=$(minikube ip)

echo ""
echo "========================================"
echo "✓ Minikube Setup Complete!"
echo "========================================"
echo ""
echo "Cluster Information:"
echo "  IP: $MINIKUBE_IP"
echo "  Namespace: $NAMESPACE"
echo ""
echo "Next Steps:"
echo "  1. Install Dapr CLI: https://docs.dapr.io/getting-started/install-dapr-cli/"
echo "  2. Install Dapr on Minikube: dapr init -k"
echo "  3. Deploy services: kubectl apply -f k8s/manifests/"
echo ""
echo "Useful Commands:"
echo "  kubectl config current-context"
echo "  kubectl get nodes"
echo "  kubectl get pods -n $NAMESPACE"
echo "  minikube dashboard"
echo "  minikube tunnel (in separate terminal for LoadBalancer services)"
echo ""
