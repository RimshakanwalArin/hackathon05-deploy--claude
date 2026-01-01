#!/bin/bash

# Phase V - Azure Prerequisites Installation Script (Linux/macOS)
# This script installs all required tools for Azure deployment

set -e

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Functions for output
write_success() {
    echo -e "${GREEN}✓${NC} $1"
}

write_error() {
    echo -e "${RED}✗${NC} $1"
}

write_info() {
    echo -e "${CYAN}→${NC} $1"
}

write_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

# Detect OS
detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        if [ -f /etc/os-release ]; then
            . /etc/os-release
            OS=$ID
        fi
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        OS="macos"
    else
        write_error "Unsupported OS: $OSTYPE"
        exit 1
    fi
    echo "$OS"
}

clear

cat << "EOF"
╔════════════════════════════════════════════════════╗
║   Phase V - Azure Prerequisites Installation       ║
╚════════════════════════════════════════════════════╝
EOF
echo ""

OS=$(detect_os)
write_info "Detected OS: $OS"
echo ""

# Step 1: Install dependencies
if [[ "$OS" == "macos" ]]; then
    write_info "Installing prerequisites for macOS..."

    # Check if Homebrew is installed
    if ! command -v brew &> /dev/null; then
        write_warning "Homebrew not found. Installing..."
        /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
        write_success "Homebrew installed"
    else
        write_success "Homebrew already installed"
    fi

    echo ""
    write_info "[1/5] Installing Azure CLI..."
    if brew list azure-cli &>/dev/null; then
        write_success "Azure CLI already installed"
    else
        brew install azure-cli
        write_success "Azure CLI installed"
    fi

    echo ""
    write_info "[2/5] Installing kubectl..."
    if brew list kubectl &>/dev/null; then
        write_success "kubectl already installed"
    else
        brew install kubectl
        write_success "kubectl installed"
    fi

    echo ""
    write_info "[3/5] Installing Helm..."
    if brew list kubernetes-helm &>/dev/null; then
        write_success "Helm already installed"
    else
        brew install kubernetes-helm
        write_success "Helm installed"
    fi

    echo ""
    write_info "[4/5] Installing Dapr CLI..."
    if brew list dapr &>/dev/null; then
        write_success "Dapr already installed"
    else
        brew install dapr
        write_success "Dapr installed"
    fi

    echo ""
    write_info "[5/5] Installing Git..."
    if brew list git &>/dev/null; then
        write_success "Git already installed"
    else
        brew install git
        write_success "Git installed"
    fi

elif [[ "$OS" == "ubuntu" || "$OS" == "debian" ]]; then
    write_info "Installing prerequisites for Ubuntu/Debian..."

    echo ""
    write_info "Updating package manager..."
    sudo apt-get update -qq

    echo ""
    write_info "[1/5] Installing Azure CLI..."
    if command -v az &> /dev/null; then
        write_success "Azure CLI already installed"
    else
        curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash
        write_success "Azure CLI installed"
    fi

    echo ""
    write_info "[2/5] Installing kubectl..."
    if command -v kubectl &> /dev/null; then
        write_success "kubectl already installed"
    else
        curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
        sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl
        rm kubectl
        write_success "kubectl installed"
    fi

    echo ""
    write_info "[3/5] Installing Helm..."
    if command -v helm &> /dev/null; then
        write_success "Helm already installed"
    else
        curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
        write_success "Helm installed"
    fi

    echo ""
    write_info "[4/5] Installing Dapr CLI..."
    if command -v dapr &> /dev/null; then
        write_success "Dapr already installed"
    else
        wget -q https://raw.githubusercontent.com/dapr/cli/master/install/install.sh -O - | /bin/bash
        write_success "Dapr installed"
    fi

    echo ""
    write_info "[5/5] Installing Git..."
    if command -v git &> /dev/null; then
        write_success "Git already installed"
    else
        sudo apt-get install git -y
        write_success "Git installed"
    fi

elif [[ "$OS" == "fedora" || "$OS" == "rhel" || "$OS" == "centos" ]]; then
    write_info "Installing prerequisites for Fedora/RHEL/CentOS..."

    echo ""
    write_info "Updating package manager..."
    sudo dnf update -y -q

    echo ""
    write_info "[1/5] Installing Azure CLI..."
    if command -v az &> /dev/null; then
        write_success "Azure CLI already installed"
    else
        sudo dnf install azure-cli -y -q
        write_success "Azure CLI installed"
    fi

    echo ""
    write_info "[2/5] Installing kubectl..."
    if command -v kubectl &> /dev/null; then
        write_success "kubectl already installed"
    else
        curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
        sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl
        rm kubectl
        write_success "kubectl installed"
    fi

    echo ""
    write_info "[3/5] Installing Helm..."
    if command -v helm &> /dev/null; then
        write_success "Helm already installed"
    else
        curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
        write_success "Helm installed"
    fi

    echo ""
    write_info "[4/5] Installing Dapr CLI..."
    if command -v dapr &> /dev/null; then
        write_success "Dapr already installed"
    else
        wget -q https://raw.githubusercontent.com/dapr/cli/master/install/install.sh -O - | /bin/bash
        write_success "Dapr installed"
    fi

    echo ""
    write_info "[5/5] Installing Git..."
    if command -v git &> /dev/null; then
        write_success "Git already installed"
    else
        sudo dnf install git -y -q
        write_success "Git installed"
    fi

else
    write_error "Unsupported Linux distribution"
    exit 1
fi

# Verification
echo ""
cat << "EOF"
╔════════════════════════════════════════════════════╗
║              Verification Results                 ║
╚════════════════════════════════════════════════════╝
EOF
echo ""

write_info "Verifying installations..."
echo ""

ALL_INSTALLED=true

if command -v az &> /dev/null; then
    write_success "Azure CLI: $(az --version | head -1)"
else
    write_error "Azure CLI: NOT INSTALLED"
    ALL_INSTALLED=false
fi

if command -v kubectl &> /dev/null; then
    write_success "kubectl: $(kubectl version --client --short 2>/dev/null | head -1)"
else
    write_error "kubectl: NOT INSTALLED"
    ALL_INSTALLED=false
fi

if command -v helm &> /dev/null; then
    write_success "Helm: $(helm version --short 2>/dev/null | head -1)"
else
    write_error "Helm: NOT INSTALLED"
    ALL_INSTALLED=false
fi

if command -v dapr &> /dev/null; then
    write_success "Dapr: $(dapr --version 2>/dev/null | head -1)"
else
    write_error "Dapr: NOT INSTALLED"
    ALL_INSTALLED=false
fi

if command -v git &> /dev/null; then
    write_success "Git: $(git --version)"
else
    write_error "Git: NOT INSTALLED"
    ALL_INSTALLED=false
fi

echo ""

if [ "$ALL_INSTALLED" = true ]; then
    cat << "EOF"
╔════════════════════════════════════════════════════╗
║  ✓ All prerequisites installed successfully!       ║
╚════════════════════════════════════════════════════╝
EOF
    echo ""
    write_info "Next steps:"
    echo "1. Run: az login (to authenticate with Azure)"
    echo "2. Run: cd scripts && ./deploy-to-azure.sh"
    echo ""
    write_info "Documentation: Read DEPLOYMENT-INSTRUCTIONS.md"
else
    cat << "EOF"
╔════════════════════════════════════════════════════╗
║  ✗ Some prerequisites are missing                 ║
╚════════════════════════════════════════════════════╝
EOF
    echo ""
    write_warning "Please install missing tools manually"
    echo "See PREREQUISITES-INSTALL.md for detailed instructions"
fi

echo ""
