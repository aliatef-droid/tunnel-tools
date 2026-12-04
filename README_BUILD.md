# Tunnel Tools - Android App Build Instructions

## Project Structure
```
TunnelTools/
├── main.py              # Main KivyMD application
├── buildozer.spec       # Buildozer configuration
├── requirements.txt     # Python dependencies
├── 1796357229711.jpg   # App icon (launcher icon)
└── README_BUILD.md      # This file
```

## Features Implemented

### From netmod@waledpro.py (Local Decryption)
- AES-ECB decryption with PKCS7 padding
- Multiple decryption keys support
- nm- link parsing (nm-ssh, nm-v2ray, nm-trojan, nm-vless, nm-shadowsocks, etc.)
- Raw Base64 blob decryption
- File upload support for batch processing

### From TunnelBot-@waledpro.py (API Decryption)
- 12 tunnel app decryption via waledpro.com API:
  - MNR TUNNEL PLUS
  - AboWaged VPN
  - Hamo Tunnel Plus
  - HA Tunnel Plus (.hat file upload)
  - APNA Tunnel Lite
  - Mx Tunnel PRO
  - MTM Tunnel Lite
  - Fx Tunnel
  - TRM Tunnel
  - TSS Tunnel
  - Open Custom
  - Wolf Custom VPN
- File upload for HA Tunnel .hat files
- ZIP file download and save

### Android App Features
- Modern Material Design 3 UI (KivyMD)
- Navigation drawer with 4 screens:
  1. **NM Decrypt** - Local decryption of nm- links
  2. **Tunnel Apps** - API-based tunnel app decryption
  3. **History** - Operation history with details
  4. **Settings** - Dark mode, key management, about
- Loading overlays with progress indicators
- Toast notifications
- File picker for saving/loading
- Copy to clipboard support
- Dark/Light theme toggle
- Persian/Arabic RTL support

## Build Requirements

### System Dependencies (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install -y \
    python3 python3-pip python3-venv \
    build-essential git zip unzip \
    openjdk-17-jdk \
    libssl-dev libffi-dev libsqlite3-dev \
    zlib1g-dev libncurses5-dev libbz2-dev \
    libreadline-dev libsqlite3-dev libgdbm-dev \
    libdb-dev libexpat1-dev liblzma-dev \
    libncursesw5-dev tk-dev uuid-dev \
    libffi-dev libssl-dev
```

### Android SDK/NDK (auto-managed by buildozer)
- Android SDK API 33
- Android NDK 25b
- Target architectures: arm64-v8a, armeabi-v7a
- Min API: 21 (Android 5.0)
- Target API: 33 (Android 13)

## Build Instructions

### Option 1: Build with Buildozer (Linux/macOS/WSL)

1. **Install buildozer:**
```bash
pip install buildozer --break-system-packages
```

2. **Navigate to project directory:**
```bash
cd TunnelTools
```

3. **Initialize buildozer (first time only):**
```bash
buildozer init
```

4. **Build debug APK:**
```bash
buildozer -v android debug
```

5. **Build release APK (requires keystore):**
```bash
# Generate keystore first:
keytool -genkey -v -keystore release.keystore -alias tunneltools -keyalg RSA -keysize 2048 -validity 10000

# Edit buildozer.spec to add keystore info:
# android.keystore = %(source.dir)s/release.keystore
# android.keystore_password = your_password
# android.keystore_alias = tunneltools
# android.keystore_alias_password = your_password

buildozer -v android release
```

6. **Find the APK:**
```bash
ls bin/*.apk
```

### Option 2: Build with GitHub Actions (Cloud)

Create `.github/workflows/build.yml`:
```yaml
name: Build Android APK

on:
  push:
    branches: [main]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Install dependencies
        run: |
          sudo apt-get update
          sudo apt-get install -y openjdk-17-jdk python3-pip git zip unzip
          pip install buildozer --break-system-packages
      
      - name: Build APK
        run: buildozer -v android debug
      
      - name: Upload APK
        uses: actions/upload-artifact@v4
        with:
          name: tunnel-tools-apk
          path: bin/*.apk
```

### Option 3: Build with Docker

```dockerfile
FROM ubuntu:22.04

RUN apt-get update && apt-get install -y \
    python3 python3-pip python3-venv \
    build-essential git zip unzip \
    openjdk-17-jdk \
    libssl-dev libffi-dev libsqlite3-dev \
    zlib1g-dev libncurses5-dev libbz2-dev \
    libreadline-dev libsqlite3-dev libgdbm-dev \
    libdb-dev libexpat1-dev liblzma-dev \
    libncursesw5-dev tk-dev uuid-dev \
    libffi-dev libssl-dev

RUN pip install buildozer --break-system-packages

WORKDIR /app
COPY . .
RUN buildozer -v android debug
```

```bash
docker build -t tunnel-tools-builder .
docker run --rm -v $(pwd)/bin:/app/bin tunnel-tools-builder
```

## Permissions Required
- `INTERNET` - API calls to waledpro.com
- `READ_EXTERNAL_STORAGE` - Reading .hat files and saving results
- `WRITE_EXTERNAL_STORAGE` - Saving decrypted ZIP files
- `ACCESS_NETWORK_STATE` - Check connectivity before API calls

## Troubleshooting

### Build fails with "SDK license not accepted"
```bash
buildozer android debug deploy run logcat
# Or manually accept licenses:
$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager --licenses
```

### Build fails with "NDK not found"
```bash
# buildozer downloads NDK automatically, but you can pre-install:
export ANDROID_NDK_HOME=/path/to/ndk/25.1.8937393
```

### App crashes on startup
- Check logcat: `adb logcat | grep python`
- Common issues: missing dependencies in requirements.txt, KV syntax errors

### API calls fail
- Check internet permission in AndroidManifest
- Verify API endpoint is accessible: `https://waledpro.com/api/tunnel`
- Check firewall/network restrictions

## Testing on Device

### Install debug APK:
```bash
adb install -r bin/tunneltols-1.0.0-arm64-v8a-debug.apk
```

### View logs:
```bash
adb logcat | grep -E "(python|tunneltols|Kivy|MDApp)"
```

## Customization

### Change App Name
Edit `buildozer.spec`:
```
title = Your App Name
```

### Change Package Name
Edit `buildozer.spec`:
```
package.name = yourpackagename
package.domain = com.yourdomain
```

### Change Colors/Theme
Edit `main.py`:
```python
self.theme_cls.primary_palette = "Blue"  # Change to: Red, Green, Purple, etc.
self.theme_cls.accent_palette = "Teal"
self.theme_cls.material_style = "M3"
```

### Add More Tunnel Apps
Edit `APPS` list in `main.py`:
```python
APPS = [
    ("key", "Display Name"),
    # Add more...
]
```

### Update API Endpoint
Edit `main.py`:
```python
API_BASE = "https://your-api.com/endpoint"
API_KEY = "your-api-key"
```

## License & Credits

- Original scripts by @waledpro
- Combined and converted to Android app
- Uses Kivy, KivyMD, pycryptodome
- Icon: 1796357229711.jpg

## Support

For issues or questions:
- Telegram: @waledpro
- Channel: https://t.me/waledpro