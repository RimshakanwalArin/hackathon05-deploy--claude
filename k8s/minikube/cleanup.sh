#!/bin/bash

# Phase V Advanced Cloud Deployment
# Minikube Cleanup Script

set -e

echo "========================================"
echo "Phase V Advanced Cloud Deployment"
echo "Minikube Cleanup"
echo "========================================"
echo ""

read -p "⚠️  This will delete the Minikube cluster. Continue? (y/N) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Cleanup cancelled."
    exit 0
fi

if ! command -v minikube &> /dev/null; then
    echo "ERROR: minikube is not installed"
    exit 1
fi

echo "Stopping Minikube..."
minikube stop

echo "Deleting Minikube cluster..."
minikube delete

echo ""
echo "✓ Cleanup complete!"
echo ""
echo "To recreate the cluster:"
echo "  ./k8s/minikube/setup.sh"
echo ""
