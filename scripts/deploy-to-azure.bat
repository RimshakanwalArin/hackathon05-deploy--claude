@echo off
REM Phase V Advanced Cloud Deployment - Azure Deployment Script (Windows)

setlocal enabledelayedexpansion

REM Configuration
set PROJECT_NAME=phase-v
set RESOURCE_GROUP=%PROJECT_NAME%-rg
set AKS_CLUSTER_NAME=%PROJECT_NAME%-aks
set LOCATION=eastus
set NODE_COUNT=3
set K8S_VERSION=1.28

set NAMESPACE=phase-v
set DAPR_NAMESPACE=dapr-system

cls
echo.
echo ╔════════════════════════════════════════════════════╗
echo ║   Phase V - Azure Deployment Automation (Windows)  ║
echo ╚════════════════════════════════════════════════════╝
echo.

REM Step 1: Check Prerequisites
echo [1/15] Checking prerequisites...
where az >nul 2>&1 || (
    echo [ERROR] Azure CLI not found. Install from: https://aka.ms/azure-cli
    pause
    exit /b 1
)
where kubectl >nul 2>&1 || (
    echo [ERROR] kubectl not found. Install from: https://kubernetes.io/docs/tasks/tools/
    pause
    exit /b 1
)
where helm >nul 2>&1 || (
    echo [ERROR] Helm not found. Install from: https://helm.sh/
    pause
    exit /b 1
)
echo [OK] Prerequisites check passed
echo.

REM Step 2: Azure Login
echo [2/15] Authenticating with Azure...
call az login
for /f "delims=" %%a in ('az account list -o tsv --query "[0].id"') do set SUB=%%a
call az account set --subscription %SUB%
echo [OK] Azure authentication successful
echo.

REM Step 3: Create Resource Group
echo [3/15] Creating Resource Group: %RESOURCE_GROUP%
call az group create --name %RESOURCE_GROUP% --location %LOCATION%
echo [OK] Resource Group created
echo.

REM Step 4: Create AKS Cluster
echo [4/15] Creating AKS Cluster: %AKS_CLUSTER_NAME%
echo This may take 5-10 minutes...
call az aks create ^
  --resource-group %RESOURCE_GROUP% ^
  --name %AKS_CLUSTER_NAME% ^
  --node-count %NODE_COUNT% ^
  --kubernetes-version %K8S_VERSION% ^
  --vm-set-type VirtualMachineScaleSets ^
  --load-balancer-sku standard ^
  --enable-managed-identity ^
  --network-plugin azure
echo [OK] AKS Cluster created
echo.

REM Step 5: Get AKS Credentials
echo [5/15] Configuring kubectl...
call az aks get-credentials --resource-group %RESOURCE_GROUP% --name %AKS_CLUSTER_NAME%
echo [OK] kubectl configured
echo.

REM Step 6: Create Namespaces
echo [6/15] Creating Kubernetes namespaces...
call kubectl create namespace %NAMESPACE% --dry-run=client -o yaml ^| kubectl apply -f -
call kubectl create namespace %DAPR_NAMESPACE% --dry-run=client -o yaml ^| kubectl apply -f -
echo [OK] Namespaces created
echo.

REM Step 7: Apply Base Manifests
echo [7/15] Applying Kubernetes base manifests...
call kubectl apply -f k8s/manifests/00-namespace.yaml
call kubectl apply -f k8s/manifests/01-rbac.yaml
echo [OK] Base manifests applied
echo.

REM Step 8: Install Dapr
echo [8/15] Installing Dapr...
call dapr init -k --namespace %DAPR_NAMESPACE%
echo [OK] Dapr installed
echo.

REM Step 9: Apply Dapr Components
echo [9/15] Applying Dapr components...
call kubectl apply -f k8s/dapr/components.yaml -n %NAMESPACE%
echo [OK] Dapr components applied
echo.

REM Step 10: Deploy Backend Services
echo [10/15] Deploying backend services...
call helm install task-service ./k8s/helm/task-service-chart -n %NAMESPACE%
call helm install notification-service ./k8s/helm/notification-service-chart -n %NAMESPACE%
call helm install audit-service ./k8s/helm/audit-service-chart -n %NAMESPACE%
echo [OK] Backend services deployed
echo.

REM Step 11: Deploy Frontend
echo [11/15] Deploying frontend...
call helm install frontend ./k8s/helm/frontend-chart -n %NAMESPACE%
echo [OK] Frontend deployed
echo.

REM Step 12: Deploy Monitoring
echo [12/15] Deploying monitoring stack...
call kubectl apply -f k8s/monitoring/prometheus-deployment.yaml -n %NAMESPACE%
call kubectl apply -f k8s/monitoring/grafana-deployment.yaml -n %NAMESPACE%
echo [OK] Monitoring stack deployed
echo.

REM Step 13: Wait for Pods
echo [13/15] Waiting for pods to be ready...
call kubectl wait --for=condition=ready pod --all -n %NAMESPACE% --timeout=300s
echo [OK] All pods ready
echo.

REM Step 14: Get Services
echo [14/15] Getting service endpoints...
echo.
echo === Service Status ===
call kubectl get services -n %NAMESPACE% -o wide
echo.
echo === Pod Status ===
call kubectl get pods -n %NAMESPACE%
echo.

REM Step 15: Display Next Steps
echo [15/15] Deployment completed successfully!
echo.
echo ╔════════════════════════════════════════════════════╗
echo ║              Deployment Complete!                 ║
echo ╚════════════════════════════════════════════════════╝
echo.
echo Next Steps:
echo.
echo 1. Access Frontend:
echo    kubectl port-forward -n %NAMESPACE% svc/frontend 3000:3000
echo    Then visit: http://localhost:3000
echo.
echo 2. Access API Documentation:
echo    kubectl port-forward -n %NAMESPACE% svc/task-service 8000:8000
echo    Then visit: http://localhost:8000/docs
echo.
echo 3. Monitor with Grafana:
echo    kubectl port-forward -n %NAMESPACE% svc/grafana 3001:3000
echo    Then visit: http://localhost:3001
echo.
echo 4. View Logs:
echo    kubectl logs -n %NAMESPACE% -f [pod-name]
echo.
echo 5. Cleanup:
echo    az group delete --name %RESOURCE_GROUP%
echo.
pause
