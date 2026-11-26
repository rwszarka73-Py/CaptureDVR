#!/bin/bash
# Capture DVR - installs the graphics driver needed for GPU (hardware) video encoding.
# Run by the app through pkexec (Ubuntu's password prompt). Only the packages below are allowed.
set -e

PKG="$1"
case "$PKG" in
    intel-media-va-driver-non-free|i965-va-driver-shaders|mesa-va-drivers) ;;
    *) echo "Capture DVR: '$PKG' is not a supported driver package." >&2; exit 2 ;;
esac

export DEBIAN_FRONTEND=noninteractive

# The Intel drivers live in Ubuntu's "multiverse" section - turn it on if needed.
if ! apt-cache policy "$PKG" 2>/dev/null | grep -q "Candidate: [0-9]"; then
    if command -v add-apt-repository >/dev/null; then
        add-apt-repository -y multiverse
    fi
    apt-get update
fi

apt-get install -y "$PKG"
echo "Installed $PKG"
