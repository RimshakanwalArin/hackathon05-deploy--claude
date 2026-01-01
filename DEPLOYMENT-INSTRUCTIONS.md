# 🚀 Phase V - Complete Deployment Instructions

Step-by-step guide to deploy Phase V Advanced Cloud Deployment to Azure using automated scripts.

---

## 📋 Pre-Deployment Checklist

Before starting, ensure you have:

### ✅ Prerequisites Installed
- [ ] Azure CLI (`az --version` should return version info)
- [ ] kubectl (`kubectl version` should work)
- [ ] Helm 3 (`helm version` should work)
- [ ] Dapr CLI (`dapr version` should work)
- [ ] OpenSSL (for generating passwords)

### ✅ Azure Account
- [ ] Active Azure subscription
- [ ] You can run `az login` successfully
- [ ] Enough quota for:
  - 3 x Standard_B2s VMs (for AKS nodes)
  - Azure Database for PostgreSQL
  - Azure Event Hubs
  - Network resources

### ✅ Local Environment
- [ ] 4GB+ free disk space
- [ ] Good internet connection
- [ ] Administrator/sudo access on your machine
- [ ] Docker installed (optional, for building images)

---

## 🔧 Installation Guide (If Prerequisites Are Missing)

### Windows 10/11

#### 1. Install Azure CLI
```powershell
# Option A: Using Chocolatey
choco install azure-cli

# Option B: Direct download
# Visit: https://aka.ms/azure-cli
```

#### 2. Install kubectl
```powershell
# Using Chocolatey
choco install kubernetes-cli

# Or download from:
# https://kubernetes.io/docs/tasks/tools/
```

#### 3. Install Helm
```powershell
choco install kubernetes-helm
```

#### 4. Install Dapr CLI
```powershell
# Download and run installer from:
# https://docs.dapr.io/getting-started/install-dapr-cli/
```

### macOS

```bash
# Install Homebrew (if not already installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install all tools
brew install azure-cli kubectl kubernetes-helm dapr
```

### Linux

```bash
# Azure CLI
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash

# kubectl
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl

# Helm
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash

# Dapr
wget -q https://raw.githubusercontent.com/dapr/cli/master/install/install.sh -O - | /bin/bash
```

---

## 🎯 Quick Deployment (5 Steps)

### Step 1: Navigate to Project Directory

```bash
cd path/to/hackathon-05-Advanced Cloud Deployment
```

### Step 2: Make Scripts Executable (Linux/macOS Only)

```bash
chmod +x scripts/deploy-to-azure.sh
```

### Step 3: Run Deployment Script

#### Windows
```batch
cd scripts
deploy-to-azure.bat
```

#### Linux/macOS
```bash
./scripts/deploy-to-azure.sh
```

### Step 4: Follow Interactive Prompts

The script will ask you to:
1. **Login to Azure** - A browser window will open
2. **Confirm resources** - Review what will be created
3. **Wait for AKS** - This takes 5-10 minutes
4. **Confirm database setup** - Creates PostgreSQL
5. **Confirm Event Hubs** - Creates Kafka replacement

### Step 5: Access Your Application

Once complete, the script will show you how to access:
- 🌐 **Frontend**: http://localhost:3000
- 📚 **API Docs**: http://localhost:8000/docs
- 📊 **Grafana**: http://localhost:3001

---

## 🔑 Environment Variables

Create `.env` files for configuration:

### Backend `.env` (services/task-service/.env)

```env
# Database
DATABASE_URL=postgresql://user:password@host:5432/phasev_db
DB_POOL_SIZE=10
DB_ECHO=false

# Dapr
DAPR_HOST=localhost
DAPR_HTTP_PORT=3500
DAPR_GRPC_PORT=50001

# Application
APP_NAME=Phase V Task Service
LOG_LEVEL=INFO
DEBUG=false

# Kafka Topics
KAFKA_BROKERS=kafka:9092
TASK_EVENTS_TOPIC=task-events
TASK_UPDATES_TOPIC=task-updates

# CORS
CORS_ORIGINS=["http://localhost:3000","http://localhost:3001"]
```

### Frontend `.env` (frontend/.env.local)

```env
# API Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws

# Application
NEXT_PUBLIC_APP_NAME=Phase V Task Manager
NEXT_PUBLIC_LOG_LEVEL=info

# Feature Flags
NEXT_PUBLIC_ENABLE_REMINDERS=true
NEXT_PUBLIC_ENABLE_RECURRING=true
```

---

## 📊 What Gets Created

### Azure Resources

| Resource | Name | Purpose |
|----------|------|---------|
| **Resource Group** | `phase-v-rg` | Container for all resources |
| **AKS Cluster** | `phase-v-aks` | Kubernetes cluster (3 nodes) |
| **PostgreSQL** | `phase-v-db-*` | Database server |
| **Event Hubs** | `phase-v-eh-*` | Message queue (Kafka alternative) |
| **Namespaces** | `phase-v`, `dapr-system` | Kubernetes namespaces |

### Kubernetes Deployments

| Service | Replicas | Port | Purpose |
|---------|----------|------|---------|
| **task-service** | 2 | 8000 | Task CRUD API |
| **notification-service** | 2 | 8002 | Reminders & notifications |
| **audit-service** | 2 | 8003 | Event audit logging |
| **frontend** | 2 | 3000 | React web application |
| **prometheus** | 1 | 9090 | Metrics collection |
| **grafana** | 1 | 3000 | Monitoring dashboards |

---

## 🔍 Verification Steps

### 1. Check Cluster Status

```bash
# Get cluster info
kubectl cluster-info

# View nodes
kubectl get nodes -o wide

# View pods
kubectl get pods -n phase-v
```

### 2. Check Service Status

```bash
# Get services
kubectl get svc -n phase-v -o wide

# Get Dapr components
kubectl get components -n phase-v

# Check Dapr status
dapr status -k
```

### 3. Test Endpoints

```bash
# Forward and test task service
kubectl port-forward -n phase-v svc/task-service 8000:8000

# In another terminal
curl http://localhost:8000/health
curl http://localhost:8000/docs  # Open in browser
```

### 4. View Logs

```bash
# View logs from all pods
kubectl logs -n phase-v -f --all-containers=true

# View logs from specific service
kubectl logs -n phase-v -l app=task-service -f
```

---

## 🌐 Post-Deployment Configuration

### 1. Update DNS Records (Optional)

If you have a domain, create DNS records:

```
api.yourdomain.com    → [AKS_LOAD_BALANCER_IP]
app.yourdomain.com    → [AKS_LOAD_BALANCER_IP]
```

### 2. Configure SSL/TLS

```bash
# Install cert-manager
helm repo add jetstack https://charts.jetstack.io
helm install cert-manager jetstack/cert-manager \
  --namespace cert-manager --create-namespace \
  --set installCRDs=true

# Create ClusterIssuer for Let's Encrypt
kubectl apply -f - <<EOF
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: letsencrypt-prod
spec:
  acme:
    server: https://acme-v02.api.letsencrypt.org/directory
    email: your-email@example.com
    privateKeySecretRef:
      name: letsencrypt-prod
    solvers:
    - http01:
        ingress:
          class: nginx
EOF
```

### 3. Enable Autoscaling

```bash
# Autoscale AKS cluster nodes
az aks enable-addons \
  --resource-group phase-v-rg \
  --name phase-v-aks \
  --addons monitoring

# Enable cluster autoscaler
az aks update \
  --resource-group phase-v-rg \
  --name phase-v-aks \
  --enable-cluster-autoscaling \
  --min-count 2 \
  --max-count 10
```

---

## 🧪 Testing the Deployment

### Test API Endpoints

```bash
# Forward task service
kubectl port-forward -n phase-v svc/task-service 8000:8000

# Test health
curl http://localhost:8000/health

# Create a task
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Test Task","description":"Testing deployment"}'

# List tasks
curl http://localhost:8000/api/v1/tasks
```

### Test Frontend

```bash
# Forward frontend
kubectl port-forward -n phase-v svc/frontend 3000:3000

# Open in browser
# http://localhost:3000
```

### Test Database Connection

```bash
# Get PostgreSQL secret
kubectl get secret -n phase-v postgres-secret -o jsonpath='{.data.connection-string}' | base64 -d

# Test connection
psql "your_connection_string"
```

---

## 🐛 Troubleshooting

### Issue: Pods Not Starting

```bash
# Check pod status
kubectl describe pod -n phase-v [pod-name]

# Check logs
kubectl logs -n phase-v [pod-name]

# Check events
kubectl get events -n phase-v --sort-by='.lastTimestamp'

# Restart pod
kubectl delete pod -n phase-v [pod-name]
```

### Issue: Database Connection Failed

```bash
# Verify secret exists
kubectl get secret -n phase-v postgres-secret

# Check secret value
kubectl get secret -n phase-v postgres-secret \
  -o jsonpath='{.data.connection-string}' | base64 -d

# Test from pod
kubectl run -it --image=postgres postgres-test --rm -- psql "$(kubectl get secret -n phase-v postgres-secret -o jsonpath='{.data.connection-string}' | base64 -d)"
```

### Issue: Service Not Accessible

```bash
# Check service endpoints
kubectl get endpoints -n phase-v

# Check selector matches pods
kubectl get pods -n phase-v -L app

# Verify service selector
kubectl describe svc -n phase-v [service-name]
```

### Issue: Dapr Not Working

```bash
# Check Dapr sidecar injection
kubectl get pods -n phase-v -o jsonpath='{range .items[*]}{.metadata.name}{"\t"}{.spec.containers[*].name}{"\n"}{end}'

# Check Dapr control plane
kubectl get pods -n dapr-system

# Check component status
kubectl get components -n phase-v -o yaml

# View Dapr logs
kubectl logs -n phase-v [pod-name] -c daprd
```

---

## 📊 Monitoring

### Access Grafana

```bash
kubectl port-forward -n phase-v svc/grafana 3001:3000
# Visit: http://localhost:3001
# Login: admin / admin
```

### Access Prometheus

```bash
kubectl port-forward -n phase-v svc/prometheus 9090:9090
# Visit: http://localhost:9090
```

### View Real-time Logs

```bash
# Install stern for better log viewing
brew install stern  # macOS
# or: https://github.com/stern/stern

# View logs for all services
stern . -n phase-v

# View logs for specific service
stern task-service -n phase-v
```

---

## 🔄 Updates and Rollback

### Update a Service

```bash
# Update task service
helm upgrade task-service ./k8s/helm/task-service-chart \
  -n phase-v \
  --values k8s/helm/values.yaml

# Wait for rollout
kubectl rollout status deployment/task-service -n phase-v
```

### Rollback a Release

```bash
# View release history
helm history task-service -n phase-v

# Rollback to previous version
helm rollback task-service -n phase-v

# Rollback to specific version
helm rollback task-service 1 -n phase-v
```

### View Deployment Status

```bash
# Watch deployment progress
kubectl rollout status deployment/task-service -n phase-v -w

# View revision history
kubectl rollout history deployment/task-service -n phase-v
```

---

## 🧹 Cleanup and Deprovisioning

### Keep Azure Resources but Delete K8s Deployments

```bash
# Delete individual services
helm uninstall task-service -n phase-v
helm uninstall notification-service -n phase-v
helm uninstall audit-service -n phase-v
helm uninstall frontend -n phase-v

# Delete namespace
kubectl delete namespace phase-v
```

### Delete Everything (Full Cleanup)

```bash
# This will DELETE all resources including:
# - AKS cluster
# - PostgreSQL database
# - Event Hubs
# - All data

az group delete --name phase-v-rg --yes --no-wait
```

### Estimate Azure Costs

Before deletion, check estimated costs:

```bash
# Get resource group details
az group show --name phase-v-rg

# View all resources
az resource list --resource-group phase-v-rg -o table
```

---

## 📚 Documentation Reference

- **Azure CLI**: https://docs.microsoft.com/en-us/cli/azure/
- **AKS**: https://docs.microsoft.com/en-us/azure/aks/
- **kubectl**: https://kubernetes.io/docs/reference/kubectl/
- **Helm**: https://helm.sh/docs/
- **Dapr**: https://docs.dapr.io/
- **PostgreSQL**: https://www.postgresql.org/docs/
- **Event Hubs**: https://docs.microsoft.com/en-us/azure/event-hubs/

---

## 💬 Common Questions

### Q: How long does deployment take?
**A:** Usually 10-15 minutes total:
- 5-10 min: AKS cluster creation
- 2-3 min: Service deployment
- 2-3 min: Waiting for pods to be ready

### Q: How much will this cost?
**A:** Approximate monthly costs:
- AKS: $30-50 (3 x Standard_B2s nodes)
- PostgreSQL: $10-20 (Basic tier)
- Event Hubs: $10-15
- **Total: ~$50-85/month**

### Q: Can I scale down to save costs?
**A:** Yes:
```bash
# Reduce node count
az aks scale --resource-group phase-v-rg --name phase-v-aks --node-count 1

# Use cheaper VM size (requires recreation)
```

### Q: How do I use my own domain?
**A:**
1. Create DNS records pointing to AKS load balancer IP
2. Configure Helm values with your domain
3. Install cert-manager for SSL certificates

### Q: Can I deploy to a different region?
**A:** Yes, modify the script or use:
```bash
az aks create --location [region-name] ...
```

---

## ✅ Deployment Checklist

- [ ] All prerequisites installed
- [ ] Azure CLI authenticated (`az login`)
- [ ] Enough Azure quota
- [ ] Scripts made executable (Linux/macOS)
- [ ] Run deployment script
- [ ] Wait for completion
- [ ] Verify with `kubectl get pods -n phase-v`
- [ ] Access frontend at http://localhost:3000
- [ ] Test API at http://localhost:8000/docs
- [ ] Monitor with Grafana at http://localhost:3001
- [ ] Read post-deployment configuration section
- [ ] Plan cleanup (saves costs when not in use)

---

**Need Help?** Check logs with: `kubectl logs -n phase-v -f [pod-name]`

**Questions?** See `AZURE-DEPLOYMENT.md` for detailed information.

---

**Last Updated:** 2026-01-01
