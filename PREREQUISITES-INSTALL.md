# 📦 Azure Prerequisites Installation Guide

مکمل guide تمام tools install کرنے کے لیے جو deployment کے لیے ضروری ہیں۔

---

## 🪟 Windows 10/11 Installation

### Step 1: Install Azure CLI

#### Option A: Using Chocolatey (آسان ترین)
```powershell
# Run as Administrator
choco install azure-cli -y
```

#### Option B: Direct Download
1. Visit: https://aka.ms/azure-cli
2. Download installer for Windows
3. Run installer
4. Follow setup wizard

#### Option C: Using Windows Package Manager
```powershell
# Run as Administrator
winget install Microsoft.AzureCLI
```

**Verify Installation:**
```powershell
az --version
# Should output: azure-cli 2.x.x
```

---

### Step 2: Install kubectl

#### Option A: Using Chocolatey
```powershell
# Run as Administrator
choco install kubernetes-cli -y
```

#### Option B: Direct Download
1. Visit: https://kubernetes.io/docs/tasks/tools/
2. Download kubectl for Windows
3. Move to a folder in PATH (e.g., `C:\Program Files\kubectl\`)
4. Add to PATH environment variable

#### Option C: Using Scoop
```powershell
scoop install kubectl
```

**Verify Installation:**
```powershell
kubectl version --client
# Should output: Client Version: v1.x.x
```

---

### Step 3: Install Helm

#### Option A: Using Chocolatey
```powershell
# Run as Administrator
choco install kubernetes-helm -y
```

#### Option B: Direct Download
1. Visit: https://github.com/helm/helm/releases
2. Download `helm-vX.X.X-windows-amd64.zip`
3. Extract the zip file
4. Move `helm.exe` to a folder in PATH

#### Option C: Using Scoop
```powershell
scoop install helm
```

**Verify Installation:**
```powershell
helm version
# Should output: version.BuildInfo{Version:"v3.x.x",...}
```

---

### Step 4: Install Dapr CLI

#### Option A: Direct Download
1. Visit: https://docs.dapr.io/getting-started/install-dapr-cli/
2. Download installer for Windows
3. Run installer
4. Restart PowerShell/CMD

#### Option B: Using Chocolatey
```powershell
# Run as Administrator
choco install dapr-cli -y
```

**Verify Installation:**
```powershell
dapr --version
# Should output: CLI version: x.x.x
```

---

### Step 5: Install Git (Optional but Recommended)

```powershell
# Run as Administrator
choco install git -y
```

**Verify:**
```powershell
git --version
```

---

### Step 6: Add to PATH (اگر دستی install کیا ہو)

1. Press `Win + X` اور `Environment Variables` تلاش کریں
2. `Edit the system environment variables` کھولیں
3. `Environment Variables` بٹن دبائیں
4. `Path` میں نئے folders شامل کریں جہاں tools ہیں
5. OK دبائیں اور PowerShell restart کریں

---

## 🍎 macOS Installation

### Step 1: Install Homebrew (اگر موجود نہیں)

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### Step 2: Install All Tools at Once

```bash
# تمام tools ایک command میں install کریں
brew install azure-cli kubectl kubernetes-helm dapr git
```

**یا انفرادی طور پر:**

```bash
# Azure CLI
brew install azure-cli

# kubectl
brew install kubectl

# Helm
brew install kubernetes-helm

# Dapr
brew install dapr

# Git
brew install git
```

### Step 3: Verify All Installations

```bash
az --version
kubectl version --client
helm version
dapr --version
git --version
```

---

## 🐧 Linux Installation

### Ubuntu/Debian

#### Step 1: Update System
```bash
sudo apt-get update
sudo apt-get upgrade -y
```

#### Step 2: Install Azure CLI
```bash
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash
```

#### Step 3: Install kubectl
```bash
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl
```

#### Step 4: Install Helm
```bash
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
```

#### Step 5: Install Dapr CLI
```bash
wget -q https://raw.githubusercontent.com/dapr/cli/master/install/install.sh -O - | /bin/bash
```

#### Step 6: Install Git
```bash
sudo apt-get install git -y
```

#### Step 7: Verify Installations
```bash
az --version
kubectl version --client
helm version
dapr --version
git --version
```

---

### Fedora/RHEL/CentOS

```bash
# Update system
sudo dnf update -y

# Azure CLI
sudo dnf install azure-cli -y

# kubectl
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl

# Helm
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash

# Dapr
wget -q https://raw.githubusercontent.com/dapr/cli/master/install/install.sh -O - | /bin/bash

# Git
sudo dnf install git -y
```

---

## 🔍 Verification Checklist

ہر tool کو verify کریں:

```bash
# Azure CLI
az --version

# Output expected:
# azure-cli                         2.x.x
# core                              2.x.x
# ...

# kubectl
kubectl version --client

# Output expected:
# Client Version: v1.x.x
# Kustomize Version: v5.x.x

# Helm
helm version

# Output expected:
# version.BuildInfo{Version:"v3.x.x",...}

# Dapr
dapr --version

# Output expected:
# CLI version: x.x.x

# Git
git --version

# Output expected:
# git version 2.x.x
```

---

## 🧪 Full Verification Script

ایک script بنائیں جو سب verify کرے:

### Windows (PowerShell)
```powershell
# Save as: verify-tools.ps1
Write-Host "Verifying Azure Prerequisites..."
Write-Host ""

# Azure CLI
Write-Host "1. Azure CLI:"
try {
    az --version | Select-Object -First 1
    Write-Host "   ✓ Installed" -ForegroundColor Green
} catch {
    Write-Host "   ✗ Not installed" -ForegroundColor Red
}

# kubectl
Write-Host "2. kubectl:"
try {
    kubectl version --client --short
    Write-Host "   ✓ Installed" -ForegroundColor Green
} catch {
    Write-Host "   ✗ Not installed" -ForegroundColor Red
}

# Helm
Write-Host "3. Helm:"
try {
    helm version --short
    Write-Host "   ✓ Installed" -ForegroundColor Green
} catch {
    Write-Host "   ✗ Not installed" -ForegroundColor Red
}

# Dapr
Write-Host "4. Dapr CLI:"
try {
    dapr --version
    Write-Host "   ✓ Installed" -ForegroundColor Green
} catch {
    Write-Host "   ✗ Not installed" -ForegroundColor Red
}

# Git
Write-Host "5. Git:"
try {
    git --version
    Write-Host "   ✓ Installed" -ForegroundColor Green
} catch {
    Write-Host "   ✗ Not installed" -ForegroundColor Red
}

Write-Host ""
Write-Host "Verification complete!"
```

### Linux/macOS (Bash)
```bash
#!/bin/bash
# Save as: verify-tools.sh
# chmod +x verify-tools.sh

echo "Verifying Azure Prerequisites..."
echo ""

# Azure CLI
echo "1. Azure CLI:"
if command -v az &> /dev/null; then
    az --version | head -1
    echo "   ✓ Installed"
else
    echo "   ✗ Not installed"
fi

# kubectl
echo "2. kubectl:"
if command -v kubectl &> /dev/null; then
    kubectl version --client --short
    echo "   ✓ Installed"
else
    echo "   ✗ Not installed"
fi

# Helm
echo "3. Helm:"
if command -v helm &> /dev/null; then
    helm version --short
    echo "   ✓ Installed"
else
    echo "   ✗ Not installed"
fi

# Dapr
echo "4. Dapr CLI:"
if command -v dapr &> /dev/null; then
    dapr --version
    echo "   ✓ Installed"
else
    echo "   ✗ Not installed"
fi

# Git
echo "5. Git:"
if command -v git &> /dev/null; then
    git --version
    echo "   ✓ Installed"
else
    echo "   ✗ Not installed"
fi

echo ""
echo "Verification complete!"
```

---

## 🔧 Troubleshooting Installation Issues

### Issue: "Command not found: az"

**Windows:**
```powershell
# Check if Chocolatey worked
Get-Command az

# If not, add to PATH manually:
# 1. Find Azure CLI installation path
# 2. Add to System Environment Variables
# 3. Restart PowerShell
```

**Linux/macOS:**
```bash
# Check PATH
echo $PATH

# Add to PATH if needed
export PATH=$PATH:/usr/local/bin
echo 'export PATH=$PATH:/usr/local/bin' >> ~/.bashrc
source ~/.bashrc
```

---

### Issue: "SSL Certificate verification failed"

```bash
# Temporary workaround (not recommended for production)
az config set core.check_ssl=no

# Better: Update CA certificates
# Windows: Update OS
# macOS: brew install curl-ca-bundle
# Linux: sudo apt-get install ca-certificates
```

---

### Issue: Permission Denied (Linux)

```bash
# If you got permission errors:
sudo chown -R $USER:$USER ~/.local/
```

---

### Issue: Older Version Installed

```bash
# Remove old version
# Windows: Control Panel > Add/Remove Programs
# macOS: brew uninstall azure-cli
# Linux: sudo apt-get remove azure-cli

# Reinstall latest version
```

---

## 📋 Post-Installation Setup

### Step 1: Azure Login Configuration

```bash
# Login to Azure
az login

# This will open browser for authentication
# You'll see output like:
# [
#   {
#     "cloudName": "AzureCloud",
#     "id": "xxxx-xxxx-xxxx",
#     "isDefault": true,
#     "name": "Your Subscription Name",
#     "state": "Enabled",
#     "tenantId": "xxxx-xxxx-xxxx",
#     "user": {
#       "name": "your-email@example.com",
#       "type": "user"
#     }
#   }
# ]
```

### Step 2: Configure kubectl Context

```bash
# After creating AKS cluster, you'll get credentials
az aks get-credentials --resource-group phase-v-rg --name phase-v-aks

# Verify kubectl can connect
kubectl cluster-info
```

### Step 3: Configure Helm

```bash
# Add common Helm repositories
helm repo add bitnami https://charts.bitnami.com/bitnami
helm repo add jetstack https://charts.jetstack.io
helm repo add dapr https://dapr.github.io/helm-charts/

# Update repositories
helm repo update
```

---

## ✅ Installation Complete Checklist

- [ ] Azure CLI installed - `az --version` works
- [ ] kubectl installed - `kubectl version` works
- [ ] Helm installed - `helm version` works
- [ ] Dapr CLI installed - `dapr --version` works
- [ ] Git installed - `git --version` works
- [ ] Azure authentication configured - `az account show` works
- [ ] All tools accessible from terminal/PowerShell
- [ ] PATH environment variables configured

---

## 🚀 اگلا قدم

جب تمام tools install ہو جائیں:

```bash
# Verify everything
az --version && kubectl version --client && helm version && dapr --version

# اگر سب کچھ کام کرے تو deployment شروع کریں:
cd scripts
./deploy-to-azure.sh  # Linux/macOS
# یا
deploy-to-azure.bat   # Windows
```

---

## 📞 Support

اگر کوئی issue آئے:

1. **Chocolatey (Windows):**
   - Visit: https://chocolatey.org/install
   - Run as Administrator

2. **Homebrew (macOS):**
   - Visit: https://brew.sh/

3. **Official Documentation:**
   - Azure CLI: https://docs.microsoft.com/en-us/cli/azure/
   - kubectl: https://kubernetes.io/docs/tools/
   - Helm: https://helm.sh/docs/
   - Dapr: https://docs.dapr.io/

---

**Last Updated:** 2026-01-01
