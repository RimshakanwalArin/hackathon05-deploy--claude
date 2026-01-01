# ⚡ Quick Installation Guide - 5 منٹ میں تیار ہو جائیں!

سب سے تیز طریقہ Azure prerequisites install کرنے کا۔

---

## 🪟 Windows Users (سب سے آسان)

### Step 1: PowerShell کھولیں (Administrator کے طور پر)

```
Windows Key + X
PowerShell (Admin) منتخب کریں
```

### Step 2: یہ کمند چلائیں

```powershell
Set-ExecutionPolicy Bypass -Scope Process -Force; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
```

### Step 3: اب یہ چلائیں (Automatic Installation)

```powershell
# اپنی project directory میں جائیں
cd path\to\hackathon-05-Advanced\ Cloud\ Deployment

# Installation script چلائیں
powershell -ExecutionPolicy Bypass -File scripts\install-prerequisites.ps1
```

**یہ خود بخود install کر دے گا:**
- ✅ Azure CLI
- ✅ kubectl
- ✅ Helm
- ✅ Dapr CLI
- ✅ Git

### Step 4: PowerShell بند اور دوبارہ کھولیں

---

## 🍎 macOS Users

### Step 1: Terminal کھولیں

### Step 2: یہ کمند چلائیں

```bash
# اپنی project directory میں جائیں
cd path/to/hackathon-05-Advanced\ Cloud\ Deployment

# Installation script چلائیں
chmod +x scripts/install-prerequisites.sh
./scripts/install-prerequisites.sh
```

یہ automatically Homebrew اور تمام tools install کر دے گا۔

---

## 🐧 Linux Users (Ubuntu/Debian)

### Step 1: Terminal کھولیں

### Step 2: یہ کمندیں چلائیں

```bash
# اپنی project directory میں جائیں
cd path/to/hackathon-05-Advanced\ Cloud\ Deployment

# Installation script چلائیں
chmod +x scripts/install-prerequisites.sh
./scripts/install-prerequisites.sh
```

---

## ✅ Verify کریں کہ تمام کچھ Install ہو گیا

ہر OS میں یہ کمند چلائیں:

```bash
# Windows (PowerShell)
az --version; kubectl version --client; helm version; dapr --version

# macOS/Linux (Terminal)
az --version && kubectl version --client && helm version && dapr --version
```

**اگر کوئی "command not found" نہ آئے تو سب ٹھیک ہے!** ✓

---

## 🔑 Azure Account Setup

### Step 1: Azure Login

```bash
az login
```

یہ آپ کے browser میں login page کھول دے گا۔

### Step 2: Subscription Select کریں

```bash
# اپنی subscription دیکھیں
az account list --output table

# اگر ایک سے زیادہ ہوں تو منتخب کریں
az account set --subscription "SUBSCRIPTION_ID"
```

---

## 🚀 اب Deployment شروع کریں

تمام tools install ہو جانے کے بعد:

```bash
# Windows
cd scripts
deploy-to-azure.bat

# macOS/Linux
cd scripts
./deploy-to-azure.sh
```

---

## 🐛 اگر کوئی Issue آئے

### Issue: "Command not found"

```bash
# Windows - PowerShell کو بند کر کے دوبارہ کھولیں
# macOS/Linux - Terminal کو بند کر کے دوبارہ کھولیں
```

### Issue: Chocolatey install نہیں ہوا (Windows)

```powershell
# Manual install
iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))

# پھر installation script دوبارہ چلائیں
```

### Issue: Permission denied (Linux)

```bash
sudo chown -R $USER:$USER ~/.local/
```

### Issue: macOS میں Homebrew slow ہے

```bash
# Homebrew mirrors کو تبدیل کریں (optional)
brew tap-new local/homebrew
```

---

## 📋 Installation Checklist

جب automatic installation مکمل ہو:

- [ ] PowerShell/Terminal میں `az --version` چلایا
- [ ] `kubectl version --client` کام کیا
- [ ] `helm version` کام کیا
- [ ] `dapr --version` کام کیا
- [ ] `az login` سے Azure authenticate کیا
- [ ] Ready: `az account show` کام کیا

---

## 🎯 تمام Tools کی تفصیل

| Tool | مقصد | Install Time |
|------|------|---------------|
| **Azure CLI** | Azure resources manage کرنا | 2 min |
| **kubectl** | Kubernetes command-line | 1 min |
| **Helm** | Kubernetes package manager | 2 min |
| **Dapr CLI** | Dapr development tools | 1 min |
| **Git** | Version control | 2 min |
| **Total** | | ~8 min |

---

## ⏱️ Time Estimate

- **Windows (Automatic):** 3-5 منٹ
- **macOS (Automatic):** 5-10 منٹ (Homebrew dependencies)
- **Linux (Automatic):** 5-10 منٹ

---

## 🆘 اگر Automatic Script کام نہ کرے

تو manual installation دیکھیں: `PREREQUISITES-INSTALL.md`

---

## 📞 اگلا قدم

1. ✅ Prerequisites install ہو گیے
2. 🔑 `az login` کریں
3. 🚀 `./deploy-to-azure.sh` (یا `.bat`) چلائیں
4. ☕ 10-15 منٹ انتظار کریں
5. 🌐 http://localhost:3000 پر اپنی app دیکھیں

---

**Last Updated:** 2026-01-01
