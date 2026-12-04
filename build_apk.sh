#!/bin/bash
# Build script for Tunnel Tools Android APK on Linux/WSL/macOS

set -e  # Exit on error

echo "============================================"
echo "Tunnel Tools - Android APK Builder"
echo "============================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_step() {
    echo -e "${BLUE}[STEP]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running in the right directory
if [ ! -f "buildozer.spec" ] || [ ! -f "main.py" ]; then
    print_error "Please run this script from the project root directory (where buildozer.spec is located)"
    exit 1
fi

# Function to install system dependencies
install_deps() {
    print_step "Installing system dependencies..."

    if command -v apt-get &> /dev/null; then
        sudo apt-get update
        sudo apt-get install -y \
            python3 python3-pip python3-venv python3-dev \
            build-essential git zip unzip \
            openjdk-17-jdk-headless \
            libssl-dev libffi-dev libsqlite3-dev \
            zlib1g-dev libncurses5-dev libbz2-dev \
            libreadline-dev libgdbm-dev libdb-dev \
            libexpat1-dev liblzma-dev libncursesw5-dev \
            tk-dev uuid-dev wget curl ca-certificates
    elif command -v dnf &> /dev/null; then
        sudo dnf install -y \
            python3 python3-pip python3-devel \
            gcc gcc-c++ make git zip unzip \
            java-17-openjdk-devel \
            openssl-devel libffi-devel sqlite-devel \
            zlib-devel ncurses-devel bzip2-devel \
            readline-devel gdbm-devel libdb-devel \
            expat-devel xz-devel ncurses-devel \
            tk-devel uuid-devel wget curl ca-certificates
    elif command -v pacman &> /dev/null; then
        sudo pacman -S --needed \
            python python-pip \
            base-devel git zip unzip \
            jdk17-openjdk \
            openssl libffi sqlite \
            zlib ncurses bzip2 readline gdbm libdb expat xz tk util-linux wget curl ca-certificates
    elif command -v brew &> /dev/null; then
        brew install python3 openjdk@17 git wget curl
        # On macOS, you may need to set JAVA_HOME manually
        export JAVA_HOME=$(/usr/libexec/java_home -v 17)
    else
        print_warning "Unknown package manager. Please install dependencies manually:"
        echo "  - Python 3.8+"
        echo "  - OpenJDK 17"
        echo "  - build tools (gcc, make, etc.)"
        echo "  - libssl, libffi, sqlite3, zlib, ncurses, bzip2, readline, gdbm, db, expat, xz, tk, uuid"
    fi
}

# Function to install buildozer
install_buildozer() {
    print_step "Installing buildozer..."
    pip3 install --no-cache-dir --break-system-packages buildozer cython
}

# Function to build debug APK
build_debug() {
    print_step "Building debug APK..."
    buildozer -v android debug
}

# Function to build release APK
build_release() {
    print_step "Building release APK..."

    if [ ! -f "release.keystore" ]; then
        print_warning "Release keystore not found. Generating one..."
        print_warning "You will be prompted for keystore password and details."
        keytool -genkey -v -keystore release.keystore -alias tunneltools -keyalg RSA -keysize 2048 -validity 10000
    fi

    # Update buildozer.spec with keystore info
    sed -i 's|#android.keystore =|android.keystore =|' buildozer.spec
    sed -i "s|#android.keystore_password =|android.keystore_password = $KEYSTORE_PASSWORD|" buildozer.spec
    sed -i "s|#android.keystore_alias =|android.keystore_alias = tunneltools|" buildozer.spec
    sed -i "s|#android.keystore_alias_password =|android.keystore_alias_password = $KEYSTORE_PASSWORD|" buildozer.spec

    buildozer -v android release
}

# Main menu
show_menu() {
    echo ""
    echo "Select build option:"
    echo "  1) Install dependencies only"
    echo "  2) Install buildozer only"
    echo "  3) Build DEBUG APK"
    echo "  4) Build RELEASE APK (requires keystore)"
    echo "  5) Full build (install deps + buildozer + debug APK)"
    echo "  6) Clean build artifacts"
    echo "  7) Show project info"
    echo "  0) Exit"
    echo ""
    read -p "Enter choice [0-7]: " choice
}

# Clean build artifacts
clean_build() {
    print_step "Cleaning build artifacts..."
    rm -rf .buildozer bin __pycache__ *.pyc
    find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    print_success "Build artifacts cleaned"
}

# Show project info
show_info() {
    echo ""
    echo "============================================"
    echo "Project Information"
    echo "============================================"
    echo "App Name: Tunnel Tools"
    echo "Package: org.waledpro.tunneltols"
    echo "Version: 1.0.0"
    echo "Min SDK: 21 (Android 5.0)"
    echo "Target SDK: 33 (Android 13)"
    echo "Architectures: arm64-v8a, armeabi-v7a"
    echo ""
    echo "Features:"
    echo "  - NM Link Decryption (local, offline)"
    echo "  - Tunnel App Decryption (12 apps via API)"
    echo "  - HA Tunnel .hat file decryption"
    echo "  - History tracking"
    echo "  - Dark/Light theme"
    echo "  - Material Design 3 UI"
    echo ""
    echo "Dependencies:"
    cat requirements.txt
    echo ""
}

# Parse command line arguments
case "${1:-}" in
    deps|dependencies)
        install_deps
        exit 0
        ;;
    buildozer)
        install_buildozer
        exit 0
        ;;
    debug)
        build_debug
        exit 0
        ;;
    release)
        build_release
        exit 0
        ;;
    full)
        install_deps
        install_buildozer
        build_debug
        exit 0
        ;;
    clean)
        clean_build
        exit 0
        ;;
    info)
        show_info
        exit 0
        ;;
    help|-h|--help)
        echo "Usage: $0 [command]"
        echo ""
        echo "Commands:"
        echo "  deps       - Install system dependencies"
        echo "  buildozer  - Install buildozer only"
        echo "  debug      - Build debug APK"
        echo "  release    - Build release APK"
        echo "  full       - Full build (deps + buildozer + debug)"
        echo "  clean      - Clean build artifacts"
        echo "  info       - Show project information"
        echo "  help       - Show this help"
        echo ""
        echo "Run without arguments for interactive menu"
        exit 0
        ;;
    "")
        # Interactive mode
        while true; do
            show_menu
            case $choice in
                1) install_deps ;;
                2) install_buildozer ;;
                3) build_debug ;;
                4)
                    read -sp "Enter keystore password: " KEYSTORE_PASSWORD
                    echo ""
                    build_release
                    ;;
                5) install_deps && install_buildozer && build_debug ;;
                6) clean_build ;;
                7) show_info ;;
                0) echo "Exiting..."; exit 0 ;;
                *) print_error "Invalid option" ;;
            esac
        done
        ;;
    *)
        print_error "Unknown command: $1"
        echo "Run '$0 help' for usage"
        exit 1
        ;;
esac