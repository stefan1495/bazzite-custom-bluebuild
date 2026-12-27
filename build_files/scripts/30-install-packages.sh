#!/usr/bin/env bash
set -euo pipefail

# renovate: datasource=custom.proton-pass depName=proton-pass versioning=regex:^(?<major>\d+)\.(?<minor>\d+)\.(?<patch>\d+)-(?<build>\d+)\.x86_64$
PROTON_PASS_URL="https://proton.me/download/pass/linux/proton-pass-1.46.0-1.x86_64.rpm"

# Upstream ships an unsigned RPM. Pin its digest from the release's SHA256SUMS.
MOONSHINE_VERSION="v0.24.0"
MOONSHINE_SHA256="5114a5ac811405b82c40fa222114e428cac00599f6a07193f9cd5f0fc23be307"
MOONSHINE_RPM="$(mktemp --suffix=.rpm)"
trap 'rm -f "$MOONSHINE_RPM"' EXIT
curl --fail --location --silent --show-error \
  "https://github.com/hgaiser/moonshine/releases/download/${MOONSHINE_VERSION}/moonshine-${MOONSHINE_VERSION#v}-1.x86_64.rpm" \
  --output "$MOONSHINE_RPM"
printf '%s  %s\n' "$MOONSHINE_SHA256" "$MOONSHINE_RPM" | sha256sum --check

dnf5 -y install \
  'https://discord.com/api/download?platform=linux&format=rpm' \
  https://persistent.oaistatic.com/codex-app-prod/linux/rpm/latest/chatgpt.x86_64.rpm \
  https://proton.me/download/mail/linux/ProtonMail-desktop-beta.rpm \
  "$PROTON_PASS_URL" \
  "$MOONSHINE_RPM" \
  /run/system-bridge.rpm \
  coolercontrol liquidctl code code-insiders ghostty docker-ce docker-ce-cli \
  containerd.io docker-buildx-plugin docker-compose-plugin podman zsh autofs syncthing \
  alsa-lib portaudio pulseaudio-libs pipewire-libs avahi-compat-libdns_sd \
  google-noto-emoji-color-fonts

# Keep release lookup and archive installation out of the package list.
bash /ctx/helpers/install-serein.sh
python3 /ctx/helpers/install-waywallen-kde-plugin.py
bash /ctx/helpers/install-sendspin-cli.sh
