# CleavOS

CleavOS is a custom Bazzite NVIDIA Open image built with the Containerfile-based [`ublue-os/image-template`](https://github.com/ublue-os/image-template) structure. The template revision used for this migration is `72e9b7c2fc9bf5a1ba642f99b6d12d7e70de96d9`.

The image is published as `ghcr.io/stefan1495/cleav-os:latest`. Builds run daily at 06:17 UTC, on pushes to `main`, and on manual dispatch. Pull requests run linting and configuration checks only; they do not build or publish the OS image.

## Installation

> [!WARNING]
> Rebasing an operating system image can make a system unbootable. Test on a disposable system first and keep a rollback path.

Rebase to the unsigned image to install its signing policy, then reboot:

```bash
rpm-ostree rebase ostree-unverified-registry:ghcr.io/stefan1495/cleav-os:latest
systemctl reboot
```

After reboot, rebase to the signed image and reboot again:

```bash
rpm-ostree rebase ostree-image-signed:docker://ghcr.io/stefan1495/cleav-os:latest
systemctl reboot
```

## Image contents

The image runs numbered build steps under [`build_files/scripts/`](build_files/scripts/), carries system configuration from [`system_files/`](system_files/), and installs these system Flatpaks after boot when networking is available:

- `one.ablaze.floorp`
- `io.github.trigg.discover_overlay`
- `com.orcaslicer.OrcaSlicer`
- `me.amankhanna.opendeck`

Renovate manages Proton Pass, Moonshine, and System Bridge versions via [`renovate.json`](renovate.json). For Moonshine, it updates the release tag and the x86_64 RPM's SHA-256 checksum together. System Bridge's RPM is built from upstream source at the pinned release version to keep its RPM version compatible with rechunker. A CleavOS build patch skips automatic DDC/CI probing to avoid stutter. Display detection, built-in backlight readings, and explicit `DISPLAY_CONTROL` API calls still work. External brightness and power are no longer read over DDC/CI during refreshes, so the web client hides controls that depend on those readings.

Orca IDE and Vesktop are optional AppImages, not bundled RPMs. With the Gear Lever Flatpak (`it.mijorus.gearlever`) installed, run `ujust cleav-install-orca` or `ujust cleav-install-vesktop` on the running image to install and integrate the app for your user.

## Verification

Images are signed with Sigstore Cosign. Verify a published image using the public key in this repository:

```bash
cosign verify --key cosign.pub ghcr.io/stefan1495/cleav-os
```
