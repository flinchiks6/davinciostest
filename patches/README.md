# Davinci hardware-fix patch

`davinci-hardware-fixes.patch` applies to
`intycat/ut-davinci@849f3f9d8b3afa64ab2aece128cfa401a4c28066`.

It is an experimental source overlay, not a vendor image. The intended vendor
base is the Global MIUI Android 11 `V12.1.4.0.RFJMIXM` configuration inspected
at dump commit `bd5ec1b1d80663fca0a0233f4f55173193d938f5`. The patch does not
supply or replace the phone's `/vendor` partition.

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
`52017991191` built the images and passed those structural checks on commit
`2f5aebb`; that run predates the corrected display configuration. No hardware
validation has been performed; an on-device boot/display/pop-up-camera test is
still required.
