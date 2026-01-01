# Phase V - Azure Prerequisites Installation Script (Windows PowerShell)
# Run as Administrator

# Color codes
$Green = "Green"
$Red = "Red"
$Yellow = "Yellow"
$Cyan = "Cyan"

function Write-Success {
    param([string]$Message)
    Write-Host "✓ $Message" -ForegroundColor $Green
}

function Write-Error-Custom {
    param([string]$Message)
    Write-Host "✗ $Message" -ForegroundColor $Red
}

function Write-Info {
    param([string]$Message)
    Write-Host "→ $Message" -ForegroundColor $Cyan
}

function Write-Warning-Custom {
    param([string]$Message)
    Write-Host "⚠ $Message" -ForegroundColor $Yellow
}

# Check if running as Administrator
if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]"Administrator")) {
    Write-Error-Custom "This script must be run as Administrator!"
    Write-Host "Please right-click PowerShell and select 'Run as Administrator'"
    exit 1
}

Clear-Host
Write-Host "╔════════════════════════════════════════════════════╗"
Write-Host "║   Phase V - Azure Prerequisites Installation       ║"
Write-Host "╚════════════════════════════════════════════════════╝"
Write-Host ""

# Step 1: Check Chocolatey
Write-Info "Checking for Chocolatey..."
if (-not (Get-Command choco -ErrorAction SilentlyContinue)) {
    Write-Warning-Custom "Chocolatey not found. Installing..."
    Set-ExecutionPolicy Bypass -Scope Process -Force
    [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
    iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
    Write-Success "Chocolatey installed"
} else {
    Write-Success "Chocolatey already installed"
}

Write-Host ""
Write-Info "Installing prerequisites with Chocolatey..."
Write-Host ""

# Step 2: Install Azure CLI
Write-Info "[1/5] Installing Azure CLI..."
if (Get-Command az -ErrorAction SilentlyContinue) {
    Write-Success "Azure CLI already installed"
    az --version | Select-Object -First 1 | Write-Host
} else {
    choco install azure-cli -y --no-progress
    if ($?) {
        Write-Success "Azure CLI installed successfully"
    } else {
        Write-Error-Custom "Failed to install Azure CLI"
    }
}

Write-Host ""

# Step 3: Install kubectl
Write-Info "[2/5] Installing kubectl..."
if (Get-Command kubectl -ErrorAction SilentlyContinue) {
    Write-Success "kubectl already installed"
    kubectl version --client --short | Write-Host
} else {
    choco install kubernetes-cli -y --no-progress
    if ($?) {
        Write-Success "kubectl installed successfully"
    } else {
        Write-Error-Custom "Failed to install kubectl"
    }
}

Write-Host ""

# Step 4: Install Helm
Write-Info "[3/5] Installing Helm..."
if (Get-Command helm -ErrorAction SilentlyContinue) {
    Write-Success "Helm already installed"
    helm version --short | Write-Host
} else {
    choco install kubernetes-helm -y --no-progress
    if ($?) {
        Write-Success "Helm installed successfully"
    } else {
        Write-Error-Custom "Failed to install Helm"
    }
}

Write-Host ""

# Step 5: Install Dapr CLI
Write-Info "[4/5] Installing Dapr CLI..."
if (Get-Command dapr -ErrorAction SilentlyContinue) {
    Write-Success "Dapr CLI already installed"
    dapr --version | Write-Host
} else {
    choco install dapr-cli -y --no-progress
    if ($?) {
        Write-Success "Dapr CLI installed successfully"
    } else {
        Write-Error-Custom "Failed to install Dapr CLI"
    }
}

Write-Host ""

# Step 6: Install Git
Write-Info "[5/5] Installing Git..."
if (Get-Command git -ErrorAction SilentlyContinue) {
    Write-Success "Git already installed"
    git --version | Write-Host
} else {
    choco install git -y --no-progress
    if ($?) {
        Write-Success "Git installed successfully"
    } else {
        Write-Error-Custom "Failed to install Git"
    }
}

Write-Host ""
Write-Host "╔════════════════════════════════════════════════════╗"
Write-Host "║              Verification Results                 ║"
Write-Host "╚════════════════════════════════════════════════════╝"
Write-Host ""

# Verification
$AllInstalled = $true

Write-Info "Verifying installations..."
Write-Host ""

if (Get-Command az -ErrorAction SilentlyContinue) {
    Write-Success "Azure CLI: $(az --version | Select-Object -First 1)"
} else {
    Write-Error-Custom "Azure CLI: NOT INSTALLED"
    $AllInstalled = $false
}

if (Get-Command kubectl -ErrorAction SilentlyContinue) {
    Write-Success "kubectl: $(kubectl version --client --short)"
} else {
    Write-Error-Custom "kubectl: NOT INSTALLED"
    $AllInstalled = $false
}

if (Get-Command helm -ErrorAction SilentlyContinue) {
    Write-Success "Helm: $(helm version --short)"
} else {
    Write-Error-Custom "Helm: NOT INSTALLED"
    $AllInstalled = $false
}

if (Get-Command dapr -ErrorAction SilentlyContinue) {
    Write-Success "Dapr CLI: $(dapr --version)"
} else {
    Write-Error-Custom "Dapr CLI: NOT INSTALLED"
    $AllInstalled = $false
}

if (Get-Command git -ErrorAction SilentlyContinue) {
    Write-Success "Git: $(git --version)"
} else {
    Write-Error-Custom "Git: NOT INSTALLED"
    $AllInstalled = $false
}

Write-Host ""

if ($AllInstalled) {
    Write-Host "╔════════════════════════════════════════════════════╗"
    Write-Host "║  ✓ All prerequisites installed successfully!       ║"
    Write-Host "╚════════════════════════════════════════════════════╝"
    Write-Host ""
    Write-Info "Next steps:"
    Write-Host "1. Close and reopen PowerShell to refresh PATH"
    Write-Host "2. Run: az login (to authenticate with Azure)"
    Write-Host "3. Run: cd scripts && deploy-to-azure.bat"
    Write-Host ""
    Write-Info "Documentation: Read DEPLOYMENT-INSTRUCTIONS.md"
} else {
    Write-Host "╔════════════════════════════════════════════════════╗"
    Write-Host "║  ✗ Some prerequisites are missing                 ║"
    Write-Host "╚════════════════════════════════════════════════════╝"
    Write-Host ""
    Write-Warning-Custom "Please install missing tools manually"
    Write-Host "See PREREQUISITES-INSTALL.md for detailed instructions"
}

Write-Host ""
Write-Host "Restart PowerShell to apply PATH changes."
Read-Host "Press Enter to exit"
