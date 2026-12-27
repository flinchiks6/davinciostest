# Davinci source, vendor, and build-file inventory

**Device:** Xiaomi Mi 9T / Redmi K20, Android codename `davinci` (also appears as `davinciin` in OTA/flash device IDs)

**Inventory date:** 2026-12-25 UTC

**Scope:** read-only inspection of public repository metadata and selected source files. For this inventory, no phone was checked and I ran no adb/fastboot commands, builds, MIUI ROM downloads, flashing, or device tests.

## Bottom line

Two experimental Halium 11 scaffolds exist for `davinci`:

1. **Ubuntu Touch:** `intycat/ut-davinci` — Ubuntu Touch 24.04-2.x, Halium 11/API 30, based on the LineageOS 23.2 kernel with a local patch series.
2. **Droidian:** `intycat/droidian-davinci` — Droidian 101/phosh, Halium 11/API 30, based on the same kernel with Droidian packaging and adaptation files.

Both require a coherent **stock MIUI Android 11 vendor** for the Halium 11/API 30 route. The official LineageOS 23.2/Android 16 option is a separate, ready-made Android route; it is not evidence of a ready Halium 16 Ubuntu Touch or Droidian port. No ready `davinci` Halium 16 port was confirmed during this inventory.

**Selected route:** **UBports / Ubuntu Touch** using the `intycat/ut-davinci` scaffold. The Droidian scaffold is retained below only as an alternative reference; it is not the selected route.

## 1. Common LineageOS source set

These repositories supply the Android device trees, kernel, HAL sources, and vendor-blob lists. The commits below are the inspected branch tips, not claims that they are immutable or currently maintained.

| Repository and ref | Inspected commit | Target path in an Android tree | Required/important files |
|---|---|---|---|
| `LineageOS/android_device_xiaomi_davinci`, `lineage-23.2` | `f4f2716f91181d667518208a676cc35c46c2adf0` | `device/xiaomi/davinci` | `BoardConfig.mk`, `device.mk`, `lineage_davinci.mk`, `lineage.dependencies`, `proprietary-files.txt`, `extract-files.py`, `setup-makefiles.py`, `AndroidProducts.mk`, `board-info.txt`, `vendor.prop`, `configs/hidl/manifest.xml`, `configs/hidl/manifest-nfc.xml`, `rootdir/etc/init.davinci.rc`, `rootdir/etc/vendor.xiaomi.hardware.motor@1.0-service.rc` |
| `LineageOS/android_device_xiaomi_sm6150-common`, `lineage-23.2` | `d1ddd0e988e170cc7c9eaa1aeab5dc1d2ebf1cce` | `device/xiaomi/sm6150-common` | `BoardConfigCommon.mk`, `sm6150.mk`, `lineage.dependencies`, `proprietary-files.txt`, `extract-files.py`, `configs/hidl/manifest.xml`, `configs/config.fs`, `rootdir/etc/recovery.fstab`, audio/GPS/Wi-Fi/media configuration under `configs/`, and `sepolicy/` |
| `LineageOS/android_kernel_xiaomi_sm6150`, `lineage-23.2` | `e03e5ba22586be70673afb5d3c3f70510524e658` | `kernel/xiaomi/sm6150` | `Makefile`, `build.config.common`, `arch/arm64/configs/vendor/sdmsteppe-perf_defconfig`, `arch/arm64/configs/vendor/davinci.config`, `arch/arm64/boot/dts/qcom/xiaomi-sdmmagpie.dts`, `arch/arm64/boot/dts/qcom/davinci-sdmmagpie-overlay.dts`, `arch/arm64/boot/dts/qcom/davinci_m0a-sdmmagpie-overlay.dts`, `arch/arm64/boot/dts/qcom/davinci_m0b-sdmmagpie-overlay.dts`, `scripts/Makefile.dtbo` |
| `LineageOS/android_hardware_xiaomi`, `lineage-23.2` | `942fd15e260a1fe75121038fe45c2f5bd0646be4` | `hardware/xiaomi` | Xiaomi HAL sources and extensions; this is a dependency of `sm6150-common` through its `lineage.dependencies` |

Dependency relationships found in the inspected files:

- `device/xiaomi/davinci/lineage.dependencies` points to `android_device_xiaomi_sm6150-common` at `device/xiaomi/sm6150-common`.
- `device/xiaomi/sm6150-common/lineage.dependencies` points to `android_kernel_xiaomi_sm6150` at `kernel/xiaomi/sm6150` and `android_hardware_xiaomi` at `hardware/xiaomi`.
- `device/xiaomi/davinci/BoardConfig.mk` includes `device/xiaomi/sm6150-common/BoardConfigCommon.mk` and `vendor/xiaomi/davinci/BoardConfigVendor.mk`.
- `device/xiaomi/sm6150-common/BoardConfigCommon.mk` includes `vendor/xiaomi/sm6150-common/BoardConfigVendor.mk` and selects `kernel/xiaomi/sm6150` with the `vendor/sdmsteppe-perf_defconfig` and device-specific `vendor/davinci.config` fragments.

This is the device-specific inventory, not a complete LineageOS/AOSP manifest. A full LineageOS build also needs the standard framework repositories referenced by the board and extraction files, including `hardware/qcom-caf`, `vendor/qcom`, `device/qcom`, `device/lineage`, and `vendor/lineage`; those are not davinci-specific files.

### Vendor-blob repositories

The official `LineageOS` vendor repository names tried earlier returned 404. The following community repositories exist and contain the required `vendor/xiaomi/...` paths. They are mirrors/community sources, not a substitute for reviewing blob provenance.

| Repository and ref | Inspected commit | Target path | Required/important files |
|---|---|---|---|
| `TheMuppets/proprietary_vendor_xiaomi_davinci`, `lineage-23.2` | `ae1fb5b3198eca4595ee8eb9b86972e793bd19c6` | `vendor/xiaomi/davinci` | `BoardConfigVendor.mk`, `davinci-vendor.mk`, `Android.bp`, `Android.mk`, and the complete `proprietary/**` blob set |
| `TheMuppets/proprietary_vendor_xiaomi_sm6150-common`, `lineage-23.2` | `63e8971981653c51f7f1ac96985326a20b7edebc` | `vendor/xiaomi/sm6150-common` | `BoardConfigVendor.mk`, `sm6150-common-vendor.mk`, `Android.bp`, `Android.mk`, and the complete `proprietary/**` blob set |

The same inspected commits are also present in these alternative repositories:

- `xiaomi-sm6150/proprietary_vendor_xiaomi_davinci` and `Dmitrij878/proprietary_vendor_davinci`, both `lineage-23.2` at `ae1fb5b3198eca4595ee8eb9b86972e793bd19c6`.
- `xiaomi-sm6150/proprietary_vendor_xiaomi_sm6150-common`, `lineage-23.2` at `63e8971981653c51f7f1ac96985326a20b7edebc`.

Choose and pin one consistent vendor source set; do not silently mix branches or ROM generations.

### Important blob-provenance details

- `device/xiaomi/davinci/proprietary-files.txt` says that, unless pinned, its files are extracted from **Xiaomi Mi 9T (`davinci`) MIUI `V12.5.2.0.RFJCNXM`**.
- The same file pins `vendor/lib64/liboemcrypto.so` with hash `6b8c5ab8cb16b7f42071ddc59ac868fa684cff4e` under the comment `# DRM - V12.1.4.0.RFJMIXM-release-keys`.
- Thus the LineageOS blob list is **not** a single coherent Global-ROM manifest. For the selected Global Android 11/Halium 11 route, resolve the vendor set explicitly instead of assuming that every blob comes from one MIUI package.
- `device/xiaomi/davinci/extract-files.py` uses `ExtractUtils.device_with_common(module, 'sm6150-common', module.vendor)` and imports `hardware/qcom-caf/sm8150`, `hardware/xiaomi`, `vendor/qcom/opensource/display`, and `vendor/xiaomi/sm6150-common`.
- `device/xiaomi/sm6150-common/proprietary-files.txt` is a shared/multi-device list with comments for other SM6150-family devices. Use the extraction module and fixups to determine the applicable entries; do not treat every common entry as davinci-specific without checking.

## 2. Ubuntu Touch / UBports route

### Device scaffold

Repository: `intycat/ut-davinci`, branch `master`, inspected commit `849f3f9d8b3afa64ab2aece128cfa401a4c28066`.

| Path | Purpose |
|---|---|
| `deviceinfo` | Device name/codename, aarch64 architecture, Halium 11, Ubuntu Touch `24.04-2.x`, kernel source/branch/defconfig, DTB and three DTBO names, boot-image header v2, page size and offsets, kernel command line |
| `build.sh` | Wrapper around the UBports generic adaptation build tools; prepares the kernel source and clang linker workaround |
| `scripts/prepare-kernel.sh` | Clones `LineageOS/android_kernel_xiaomi_sm6150` `lineage-23.2`, creates `ut-halium-11`, applies the patch series, and installs `arch/arm64/configs/halium.config` |
| `kernel-patches/apply.sh`, `kernel-patches/series`, `kernel-patches/01-dtc-ext.patch` through `kernel-patches/09-hostldflags-env.patch` | Nine-patch kernel series; `kernel-patches/README.md` documents the patches and their provenance |
| `kernel-patches/old/` | Historical patches, not part of the default series |
| `kernel-fragments/halium.config` | Halium/LXC/AppArmor/container kernel configuration fragment |
| `overlay/**` | Ubuntu Touch device configuration and overlays: `etc/deviceinfo/devices/halium.yaml`, `etc/gbinder.conf`, `etc/ofono/**`, `etc/ubuntu-touch-session.d/android.conf`, USB/moded configuration, systemd units, udev rules, and Android vendor overrides |
| `scripts/gen-udev-rules.py` | Generates the Android udev rules from ueventd inputs |
| `scripts/verify-artifacts.sh` | Read-only checks for boot/DTBO/vbmeta image headers and layout |
| `.github/workflows/build.yml` | GitHub Actions build and artifact workflow |

The scaffold's default CI outputs are `boot.img`, `dtbo.img`, and `vbmeta.img`; a `full` run adds `system.img`. The artifact name is `ut-davinci-images`.

### UBports build tools and downloaded build inputs

Repository: `ubports/porting/community-ports/halium-generic-adaptation-build-tools` on GitLab.

Inspected branch tips:

- `main`: `585716f65a0fd5dc46efe7a552e4b5213fdbfb0d`
- `halium-11`: `41435c7998e7e9fb38fa02ba76a0fb9dea0f6016`

Relevant files include:

- `build.sh`, `build-kernel.sh`, `common_functions.sh`
- `make-bootimage.sh`, `make-dtboimage.sh`
- `prepare-fake-ota.sh`, `system-image-from-ota.sh`
- `deviceinfo.sample` on `main` (the inspected `halium-11` tree did not contain that sample)
- `.gitlab-ci.yml` and `gsi-port-ci.yml` for the upstream CI model

Important branch distinction: the inspected `ut-davinci` `build.sh` clones the build-tools repository **without a `-b` option**, so it currently selects the repository's default `main` branch. The branches are not drop-in equivalent for this scaffold:

- The inspected `main` `prepare-fake-ota.sh` selects the Halium GSI using `deviceinfo_halium_version` and has a default `24.04-2.x` rootfs channel.
- The inspected `halium-11` `prepare-fake-ota.sh` instead switches on `deviceinfo_bootimg_os_version` and expects `11`; its built-in rootfs choices are `focal` and `24.04-1.x`. The davinci scaffold sets `deviceinfo_bootimg_os_version="11.0.0"` and `deviceinfo_ubuntu_touch_release="24.04-2.x"`, so pinning `halium-11` without changing the scaffold or supplying overrides would not reproduce the same full-image flow.

A reproducible local/CI setup should explicitly choose and pin a compatible build-tools revision, with `main` being the branch assumed by the scaffold as written.

The build-tools scripts fetch these external inputs (URLs and channels are branch-dependent):

- Ubuntu Touch rootfs `ubuntu-touch-android9plus-rootfs-arm64.tar.gz` from `ci.ubports.com` (`24.04-2.x` on the inspected `main` script; `24.04-1.x` on the inspected `halium-11` script).
- Generic Halium system image `halium_halium_arm64.tar.xz` from the UBports Jenkins `halium-11.0` job.
- Image-signing keyrings from `https://system-image.ubports.com/gpg/` (`image-master.tar.xz`, `image-signing.tar.xz`, and their `.asc` files).
- The build tools' configured Halium initramfs/clang prebuilts; see `deviceinfo.sample` and `build-kernel.sh` for the exact settings.

Reference only, not a davinci device tree: `ubports/porting/community-ports/android11/xiaomi-mi-a3/kernel-xiaomi-laurel_sprout`, branch `halium-11`, is the same SM6150-family kernel lineage used as a patch reference by `ut-davinci`.

### Boot geometry follow-up (2026-12-25)

The pinned UT scaffold leaves `deviceinfo_bootimg_partition_size` unset. In the
inspected `make-bootimage.sh`, `avb_add_hash_footer` is called only when that
variable is non-empty. Consequently, a successful CI header check does not prove
that the produced `boot.img` has the partition padding/AVB footer expected by an
Android 11 davinci device tree.

Two inspected Android 11 custom-ROM device trees provide a reference geometry:

- `ArrowOS-Devices/android_device_xiaomi_davinci`, branch `arrow-11.0` (branch
  tip `4eacfccfe7b9d0c5c7c858d51282c74ba0ab1afe`): `BoardConfig.mk` specifies
  `BOARD_BOOTIMAGE_PARTITION_SIZE := 134217728`,
  `BOARD_SYSTEMIMAGE_PARTITION_SIZE := 3758096384` (3584 MiB),
  `BOARD_VENDORIMAGE_PARTITION_SIZE := 1610612736` (1536 MiB), and
  `BOARD_AVB_ENABLE := true`.
- `ArianK16a/android_device_xiaomi_davinci`, branch `lineage-18.1` (branch tip
  `0f61008b72e3eed82b07b0fb433f72d399c7f36a`): the same boot/system/vendor
  sizes and `BOARD_AVB_ENABLE := true`, with AVB flags `3`. Its conditional
  header selection uses header v2 when the DTB is separated, which is relevant
  to the pinned UT scaffold but is not proof of the phone's header.

These are custom-ROM references, **not stock MIUI images and not current
LineageOS 23.2/Android 16 configuration**. In particular, the official LOS
`lineage-18.0` common tree inspected during this follow-up has a different
dynamic-partition layout and a `0x04000000` (64 MiB) boot value; the 128 MiB
value must not be generalized to every LOS branch. The user's reported
`partition-size:system` value is 3758096384 bytes, which matches the A11
reference, but the exact installed MIUI build and boot/vendor partition sizes
remain unverified.

The workflow therefore sets the reference boot size explicitly and runs both
`avbtool verify_image` (embedded VBMeta and boot hash descriptor) and a
structural check for the 128 MiB image and its `AVBf` footer. `verify_image`
checks the internal hash, not OEM-signature trust or bootloader acceptance.
These are build checks, not a hardware-boot result or a claim that every device
must use this layout. The separate `systempart`/dynamic-partitions
question still requires device preflight: LineageOS 23.2 describes retrofit
dynamic partitions, whereas the selected installation route is Global MIUI
Android 11. No universal `fastboot flash system` sequence is asserted without
that check.

Source links:

- https://github.com/ArrowOS-Devices/android_device_xiaomi_davinci/blob/arrow-11.0/BoardConfig.mk
- https://github.com/ArianK16a/android_device_xiaomi_davinci/blob/lineage-18.1/BoardConfig.mk

## 2.1 Hardware-fix overlay follow-up (2026-12-25)

The experimental patch is `patches/davinci-hardware-fixes.patch`, applied to
`intycat/ut-davinci@849f3f9d8b3afa64ab2aece128cfa401a4c28066` by the Ubuntu
Touch workflow. Its display override uses
`service vndservicemanager /vendor/bin/vndservicemanager /dev/vndbinder` with
`setenv LD_PRELOAD libselinux_stubs.so`, matching the user's working runtime
configuration rather than preserving the scaffold's `/system/bin/servicemanager`
override.

The Global source inspected for the camera/init and udev changes is
`Joker-V2/xiaomi_davinci_dump`, branch
`davinci-user-11-RKQ1.200826.002-V12.1.4.0.RFJMIXM-release-keys`, commit
`bd5ec1b1d80663fca0a0233f4f55173193d938f5`. Its metadata identifies
`Xiaomi/davinci/davinci:11/RKQ1.200826.002/V12.1.4.0.RFJMIXM:user/release-keys`
and `is_ab: false`; that metadata does not establish the phone's actual A/B or
partition layout.

The patch replaces `vendor/etc/init/init.davinci.rc` at the same path rather
than adding a duplicate `vendor.motor` service. Android 11 init loads the files
in `/{system,vendor,odm,product}/etc/init/`; the Global file retains its stock
cpuset, voltage and LED settings, while `vendor.motor` gets `disabled` and a
`sys.boot_completed=1` start action. The generated udev file contains the
Global `wlan` rule and the init-derived `drv8846_dev`/`akm09970` camera-node
rules. The `device-hacks` hook waits for `vendor.wifi_hal_legacy` and `/dev/wlan`
with bounded loops before writing `ON`. The motor delay follows the davinci
custom-ROM commit `fb0385f362550dea8c2378912b8c5b8da6f1696f` ("Start motor hal
service only on boot completed"); it is an analogue, not runtime proof that
motor registration or camera hardware works.

The actual UBports `mount-halium-overlay` helper at
`a55711b5178e1d134980ddb4301279ce4f6eadbb` (also present on
`ubports/24.04-2.x`) selects `/opt/halium-overlay/` when overlaystore is
enabled. It maps a relative `android/vendor/...` path to host
`/android/vendor/...` before LXC starts; it is not a mapping to a fictional
host `/vendor` path. No `.halium-overlay-dir` is needed for the existing
`device-hacks` target or for replacing same-named init files.

`scripts/verify-davinci-overlays.py` checks the source overlay and, in
`archive` mode, the required `system/opt/halium-overlay/...` members of
`device_davinci.tar.xz`. In `rootfs` mode it uses `debugfs` to check the same
files at `/opt/halium-overlay/...` in the raw `out/rootfs.img` without mounting
it. Full CI run `52025555724` succeeded on commit `e0c96de`: it built the
boot/DTBO/vbmeta and Ubuntu Touch system images and passed the source,
device-tarball, raw-rootfs, AVB, and image-layout structural checks. These are
not hardware results. No flash, display, Wi-Fi, camera, or other hardware test
has been performed.

## 3. Droidian route

### Device scaffold

Repository: `intycat/droidian-davinci`, branch `master`, inspected commit `ec7e98009dd430a4f2f0fdc8aa797c5dd597551f`.

| Path | Purpose |
|---|---|
| `scripts/bootstrap-kernel.sh` | Clones the LineageOS 23.2 kernel and applies the Droidian kernel overlay |
| `kernel/overlay/debian/**` | Debian kernel packaging, including `control`, `rules`, `kernel-info.mk`, `dtbo_config.cfg`, and `source/format` |
| `kernel/overlay/droidian/**` | Droidian kernel configuration: `davinci.config` and `common_fragments/halium.config`, `droidian.config`, `container.config`, `debug.config` |
| `adaptation/**` | `adaptation-xiaomi-davinci` Debian source package and device configuration, ofono, phosh, udev, systemd, and quirk files |
| `image/community_devices.yml` | Community device entry `xiaomi_davinci`: arm64, phosh phone, API level 30, internal package repository |
| `scripts/build-kernel-docker.sh` | Builds kernel Debian packages in the Droidian build container |
| `scripts/build-adaptation-docker.sh` | Builds adaptation packages in the Droidian build container |
| `scripts/build-image-docker.sh` | Builds the fastboot image with debos and the Droidian rootfs-builder container |
| `scripts/verify-image.sh` | Read-only inspection of the resulting zip, boot/DTBO headers, LVM userdata, and expected packages |
| `scripts/fetch-miui-rom.sh` | Resumable downloader for the stock Global Android 11 fastboot ROM |
| `scripts/check-host.sh`, `scripts/collect-device-info.sh` | Host checks and read-only device-inventory helper (not run for this task) |
| `Makefile` | Local convenience targets for host check, device info, kernel bootstrap/build, adaptation build, and clean |
| `.github/workflows/build.yml`, `docs/ci.md`, `docs/image.md` | CI workflow and image/installation documentation |

The image workflow has three jobs: `kernel`, `adaptation`, and `image`. Artifacts are `kernel-debs`, `adaptation-debs`, and `droidian-image`. The resulting image pattern is `build/images/droidian-UNOFFICIAL-phosh-phone-xiaomi_davinci-api30-arm64-*.zip`; the image writes `boot`, `dtbo`, `vbmeta`, and `userdata`, and does not replace `vendor` or `super`.

### External Droidian build inputs

| Repository/artifact | Ref or version | Required files/role |
|---|---|---|
| `droidian-images/droidian` | branch `droidian`, inspected commit `b1fe26b4da12227094a19b7665b63cfa5e7dd2c0` | `devices.yml`, `generate_device_recipe.py`, `apt/`, and initialized submodules. The scaffold specifically checks `rootfs-templates/device.yaml` and runs `generate_device_recipe.py` |
| `droidian-releng/rootfs-templates` | submodule of `droidian-images/droidian` | Rootfs image templates, including `device.yaml` |
| `droidian-releng/android-image-flashing-template` | submodule of `droidian-images/droidian` | Fastboot image/flashing template; the scaffold initializes all submodules |
| `droidian-releng/android-recovery-flashing-template` | submodule of `droidian-images/droidian` | Initialized by the scaffold's submodule command, although this route uses the fastboot image rather than a recovery zip |
| `droidian-devices/common_fragments` | branch `4.14-android`, inspected commit `438e885f38dba4840677b5b4f8bf5166e21e2b32` | Source of `halium.config`, `droidian.config`, `container.config`, and `debug.config`; copies are carried in the davinci kernel overlay |
| `droidian/linux-packaging-snippets` | default branch `droidian` | Kernel packaging snippets installed inside the build container |
| `quay.io/droidian/build-essential:current-amd64` | container image | Kernel/adaptation build environment |
| `quay.io/droidian/rootfs-builder:current-amd64` | container image | Privileged debos/rootfs/LVM image builder and verifier |
| `multiarch/qemu-user-static` | container/image | aarch64 binfmt registration on an amd64 runner |
| Droidian snapshot `101` | `DROIDIAN_VERSION` default | Rootfs version used by the inspected workflow |

The verifier expects packages including `linux-bootimage-xiaomi-davinci`, `adaptation-xiaomi-davinci`, `adaptation-xiaomi-davinci-configs`, `android-system-gsi-30`, and `adaptation-hybris-api30-phone`.

### Stock MIUI Android 11 vendor package

The Droidian scaffold pins the Global fastboot package:

```text
davinci_global_images_V12.1.4.0.RFJMIXM_20210727.0000.00_11.0_global_9ce20c36aa.tgz
```

`scripts/fetch-miui-rom.sh` uses these mirrors:

```text
https://cdnorg.d.miui.com/V12.1.4.0.RFJMIXM/davinci_global_images_V12.1.4.0.RFJMIXM_20210727.0000.00_11.0_global_9ce20c36aa.tgz
https://bn.d.miui.com/V12.1.4.0.RFJMIXM/davinci_global_images_V12.1.4.0.RFJMIXM_20210727.0000.00_11.0_global_9ce20c36aa.tgz
```

The previously inspected firmware page listed MD5 `9ce20c36aaef598af2c24c205ac72a79`; verify the downloaded package against the ROM's checksum metadata rather than relying only on the filename. The package must supply the normal fastboot flashing files, including `flash_all.sh` (not the lock-script variant) and the Android 11 `vendor` image/files. Inspect the package's `images/anti_version.txt` or the flashing script's ARB fallback before any downgrade; that index was **not** verified in this read-only inventory.

## 4. GitHub Actions and artifact map

| Route | Workflow | Trigger/inputs | Artifacts and outputs | Important constraints |
|---|---|---|---|---|
| Ubuntu Touch | `intycat/ut-davinci/.github/workflows/build.yml` | `workflow_dispatch` with optional `full`; `v*` tags | `ut-davinci-images`; default `boot.img`, `dtbo.img`, `vbmeta.img`; `full` adds `system.img` | `ubuntu-22.04`, 360-minute job timeout; clones GitLab build tools and downloads UBports rootfs/GSI/keyrings; no USB access |
| Droidian | `intycat/droidian-davinci/.github/workflows/build.yml` | `workflow_dispatch` with `droidian_version` (default `101`); `v*` tags | `kernel-debs`, `adaptation-debs` (7-day retention), `droidian-image` (14-day retention) | `ubuntu-24.04`; privileged Docker containers, qemu-user binfmt, loop devices and LVM; no USB access |

### Follow-up CI result (2026-12-26)

- Run [`51951644651`](https://github.com/flinchiks6/davinciostest/actions/runs/51951644651)
  on commit `adb8caa7f89ac69037c49d71cdf1294207c0fac6` completed successfully
  with `full=false` (boot-only). Its `ut-davinci-boot` artifact had ID
  `17914317981` and ZIP size `20,737,507` bytes.
- Full run [`51954112627`](https://github.com/flinchiks6/davinciostest/actions/runs/51954112627)
  on commit `5f0de846175307456ecad32517487c3b275b32f6` completed successfully
  in 29m26s. The `Verify davinci boot partition geometry` step ran both
  `avbtool verify_image --image out/boot.img` and
  `scripts/verify-davinci-boot.py out/boot.img`; both passed. The full
  `system.img` build and upload passed, and the separate
  `Verify image headers and layout` step also passed.
- Full-run artifacts are `ut-davinci-boot` ID `17915297338` (ZIP
  `20,737,775` bytes; `boot.img`, `dtbo.img`, `vbmeta.img`) and
  `ut-davinci-system` ID `17915159973` (ZIP `1,180,240,972` bytes;
  `system.img`).
- `gh run download` and a separate `wget` attempt both failed while following
  the GitHub artifact redirect to Azure with `EOF`/network errors. Therefore no
  local copy of the new `boot.img` was available for an independent header,
  cmdline, initramfs, DTBO, or partition-layout inspection. The successful CI
  checks are build-time structural verification, not hardware boot proof.
- The earlier full run `51875886932` succeeded before the boot-geometry fix;
  its artifacts must not be presented as the corrected images.

Both workflows use `actions/checkout@v4` and `actions/upload-artifact@v4`. No workflow was run during the original read-only inventory.

For a build-only first attempt, the Ubuntu Touch workflow has the lighter default artifact path (kernel/boot/DTBO/vbmeta), while the Droidian workflow produces a complete fastboot zip and includes an image verifier but has heavier Docker, qemu, loop-device, and LVM requirements. This is a build-complexity comparison only, not a hardware-readiness judgment.

GitHub Actions is suitable for building, checking, and generating artifacts. Unlocking, flashing, and device debugging must remain on the user's local Windows PC because a hosted runner has no USB connection to the phone. The `F:\adb>` prompt does not establish a local Linux build host; the Droidian build scripts specifically require Linux/Docker, so use CI or an explicitly prepared Linux build environment if a local build is wanted.

## 5. Unresolved items and cautions

- **Implementation status:** UBports / Ubuntu Touch is selected. The follow-up
  full CI build passed its structural/AVB and image-layout checks; no flashing
  or hardware validation was performed by the agent.
- **No fresh device verification:** this task did not inspect the phone, its current vendor, its exact model variant, or its ARB state.
- **ARB:** do not rely on claims that `davinci` has no anti-rollback protection. Compare the exact ROM's ARB index with the device index before any downgrade or flashing operation.
- **Vendor consistency:** the LineageOS blob list names a China MIUI default plus a Global-pinned DRM blob. Do not mix China, Global, Axion/LineageOS 24, or Android 16 vendor files with the Halium 11/API 30 route without a compatibility review.
- **Halium 16:** official LineageOS 23.2/Android 16 and generic Halium 16 branches do not constitute a ready `davinci` Halium 16 port.
- **Scaffold documentation:** repository READMEs/docs contain historical and device-test claims. This inventory verifies repository contents and script behavior only; it does not independently validate bootability, hardware functionality, or those claims.
- **Vendor mirrors:** the usable vendor repositories found are community mirrors/forks. Pin a reviewed source and commit before building.

## Source links

- https://github.com/LineageOS/android_device_xiaomi_davinci
- https://github.com/LineageOS/android_device_xiaomi_sm6150-common
- https://github.com/LineageOS/android_kernel_xiaomi_sm6150
- https://github.com/LineageOS/android_hardware_xiaomi
- https://github.com/TheMuppets/proprietary_vendor_xiaomi_davinci
- https://github.com/TheMuppets/proprietary_vendor_xiaomi_sm6150-common
- https://github.com/intycat/ut-davinci
- https://github.com/intycat/droidian-davinci
- https://gitlab.com/ubports/porting/community-ports/halium-generic-adaptation-build-tools
- https://github.com/droidian-images/droidian
- https://github.com/droidian-devices/common_fragments
