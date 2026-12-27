# Davinci patches

Both patches apply to `intycat/ut-davinci@849f3f9d8b3afa64ab2aece128cfa401a4c28066`.
The CI workflow applies the hardware overlay first and the kernel fragment second.

## Hardware-fix overlay

`davinci-hardware-fixes.patch` is an experimental source overlay, not a vendor
image. The intended vendor base is the Global MIUI Android 11
`V12.1.4.0.RFJMIXM` configuration inspected at dump commit
`bd5ec1b1d80663fca0a0233f4f55173193d938f5`. The patch does not supply or
replace the phone's `/vendor` partition.

The display override uses the working runtime configuration:
`service vndservicemanager /vendor/bin/vndservicemanager /dev/vndbinder`
followed by `setenv LD_PRELOAD libselinux_stubs.so`. The patch adds the Global
`init.davinci.rc` with delayed `vendor.motor` startup, init-derived camera udev
permissions, and a bounded Wi-Fi activation hook. The generated
`70-android.rules` is checked in; to regenerate it, extract the matching
Global `system/system/etc/ueventd.rc` and `vendor/ueventd.rc`, then run:

```sh
./scripts/gen-udev-rules.py \
  --out overlay/system/usr/lib/udev/rules.d/70-android.rules \
  system-ueventd.rc vendor-ueventd.rc
```

The generator adds the two camera nodes declared by the Global
`init.davinci.rc`; they are not ueventd entries. Validate the result with:

```sh
python3 ../scripts/verify-davinci-overlays.py source .
```

CI also checks the packaged device tarball and the raw `out/rootfs.img` with
`scripts/verify-davinci-overlays.py archive` and `rootfs` modes. Full CI run
`52031832928` built the images with both patches and passed those structural
checks on commit `a49acfe`. The earlier hardware-only run `52025555724`
passed on `e0c96de`. No hardware validation has been performed; an on-device
boot/display/pop-up-camera/Waydroid test is still required.

## Waydroid kernel fragment

`davinci-waydroid-kernel.patch` changes only `kernel-fragments/halium.config`.
It keeps the plain `binder`, `hwbinder` and `vndbinder` nodes for Halium and
adds `anbox-binder`, `anbox-hwbinder` and `anbox-vndbinder` for Waydroid's
HALIUM_11 binder domain.

This kernel's `drivers/android/binder.c` creates static device nodes only when
`CONFIG_ANDROID_BINDERFS` is disabled. The patch therefore disables BinderFS;
this is also the mode used by the davinci Droidian Halium configuration. It
enables `SYNC_FILE` and `SW_SYNC` for the HWC sync interface. It does not add
`SW_SYNC_USER`, which is not defined by this kernel.

The networking delta enables bridge filtering, address-type matching and cgroup
classification, while retaining the existing veth, checksum and IPv4 NAT
support. IPv6 NAT is not enabled by this patch; Waydroid's current network
script makes it optional.

CI runs `scripts/verify-waydroid-kernel-config.py` in `fragment` mode before
the build and in `merged` mode against the actual kernel `.config` afterward.
These checks do not install Waydroid, download an Android image, or prove that
the container starts on a phone. Device testing still needs a compatible
Android 11 vendor/system image and a separate `waydroid init` test.
