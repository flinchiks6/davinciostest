#!/usr/bin/env python3
"""Check davinci's hardware-fix overlay in source, a tarball, or a rootfs image.

This is a structural check, not a hardware test.  In particular, it cannot
prove that Android init loaded a bind mount or that Wi-Fi/camera works on the
phone.  Archive and rootfs modes check the paths produced by the UBports
packaging step, where an incorrect overlay layout would otherwise be easy to
miss.  Rootfs mode uses debugfs and therefore does not mount the image.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tarfile
from pathlib import Path


DISPLAY_RC = "android/vendor/etc/init/vndservicemanager.rc"
INIT_RC = "android/vendor/etc/init/init.davinci.rc"
DEVICE_HACKS = "usr/libexec/lxc-android-config/device-hacks"
UDEV_RULES = "usr/lib/udev/rules.d/70-android.rules"

REQUIRED_FILES = (DISPLAY_RC, INIT_RC, DEVICE_HACKS, UDEV_RULES)
STALE_FILES = (
    "android/vendor/etc/init/.halium-overlay-dir",
    "android/vendor/etc/init/zz-davinci-camera.rc",
    "usr/libexec/.halium-overlay-dir",
)


def _require(errors: list[str], condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def _check_contents(errors: list[str], read) -> None:
    """Check the logical overlay files through a source or archive reader."""

    try:
        display = read(DISPLAY_RC).decode("utf-8")
        init = read(INIT_RC).decode("utf-8")
        hacks = read(DEVICE_HACKS).decode("utf-8")
        rules = read(UDEV_RULES).decode("utf-8")
    except (KeyError, OSError, UnicodeDecodeError) as exc:
        errors.append(f"required overlay file is missing or unreadable: {exc}")
        return

    _require(
        errors,
        "service vndservicemanager /vendor/bin/vndservicemanager /dev/vndbinder\n"
        "    setenv LD_PRELOAD libselinux_stubs.so\n" in display,
        "vendor vndservicemanager with libselinux_stubs.so preload is missing",
    )
    _require(
        errors,
        not re.search(r"(?m)^service vndservicemanager /system/bin/servicemanager",
                      display),
        "display override still uses /system/bin/servicemanager",
    )

    _require(
        errors,
        len(re.findall(r"(?m)^service vendor\.motor ", init)) == 1,
        "init.davinci.rc must define vendor.motor exactly once",
    )
    motor = re.search(
        r"(?ms)^service vendor\.motor .*?(?=^\S|\Z)", init
    )
    _require(errors, motor is not None, "vendor.motor service block is missing")
    if motor is not None:
        _require(errors, "    disabled\n" in motor.group(0),
                 "vendor.motor must be disabled during the early hal class start")
    _require(
        errors,
        re.search(r"(?m)^on property:sys\.boot_completed=1\s*$", init) is not None,
        "vendor.motor has no boot-completed trigger",
    )
    _require(
        errors,
        re.search(r"(?m)^    start vendor\.motor\s*$", init) is not None,
        "vendor.motor is not started after boot completion",
    )
    for node in ("drv8846_dev", "akm09970"):
        _require(
            errors,
            f"/dev/{node}" in init,
            f"Global init camera node /dev/{node} is missing",
        )
    # These stock settings guard against replacing the Global file with a
    # camera-only fragment instead of preserving its other device setup.
    for setting in (
        "write /dev/cpuset/top-app/cpus 0-7",
        "setprop persist.vendor.cp.taper_term_mv 6500",
        "chown system system /sys/class/leds/green/step_ms",
    ):
        _require(errors, setting in init, f"stock init.davinci.rc setting lost: {setting}")

    for token in (
        "vendor.wifi_hal_legacy",
        "/dev/wlan",
        'printf \'ON\\n\' > /dev/wlan',
        '[ "$n" -lt 150 ]',
    ):
        _require(errors, token in hacks, f"device-hacks requirement is missing: {token}")
    _require(errors, "systemctl" not in hacks,
             "Wi-Fi hook must not depend on a host systemd Wi-Fi unit")

    for rule in (
        'ACTION=="add", KERNEL=="wlan", OWNER="root", GROUP="1010", MODE="0660"',
        'ACTION=="add", KERNEL=="drv8846_dev", OWNER="system", GROUP="1006", MODE="0660"',
        'ACTION=="add", KERNEL=="akm09970", OWNER="system", GROUP="1006", MODE="0660"',
    ):
        _require(errors, rule in rules, f"generated udev rule is missing: {rule}")


def check_source(root: Path) -> list[str]:
    errors: list[str] = []
    overlay = root / "overlay" / "system"

    def read(relative: str) -> bytes:
        return (overlay / relative).read_bytes()

    _check_contents(errors, read)
    for relative in STALE_FILES:
        _require(errors, not (overlay / relative).exists(),
                 f"stale or overly broad overlay entry: {relative}")
    return errors


def check_archive(archive: Path) -> list[str]:
    errors: list[str] = []
    prefix = "system/opt/halium-overlay/"
    try:
        with tarfile.open(archive, mode="r:xz") as tar:
            members = {
                member.name.removeprefix("./"): member
                for member in tar.getmembers()
                if member.isfile()
            }

            def read(relative: str) -> bytes:
                member = members[prefix + relative]
                extracted = tar.extractfile(member)
                if extracted is None:
                    raise OSError(f"cannot read archive member {member.name}")
                return extracted.read()

            _check_contents(errors, read)
            for relative in STALE_FILES:
                _require(errors, prefix + relative not in members,
                         f"stale or overly broad archive entry: {prefix + relative}")
            for relative in REQUIRED_FILES:
                _require(errors, prefix + relative in members,
                         f"overlay file was not packaged: {prefix + relative}")
    except (OSError, tarfile.TarError) as exc:
        errors.append(f"cannot inspect device tarball {archive}: {exc}")
    return errors


def check_rootfs(image: Path) -> list[str]:
    """Check files in the raw ext4 rootfs without mounting it."""

    errors: list[str] = []
    prefix = "/opt/halium-overlay/"

    def debugfs(command: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            ["debugfs", "-R", command, str(image)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=30,
            check=False,
        )

    def exists(relative: str) -> bool:
        result = debugfs(f"stat {prefix}{relative}")
        output = result.stdout + result.stderr
        if b"Inode:" in output:
            return True
        if b"not found" in output.lower() or b"could not" in output.lower():
            return False
        raise OSError(
            f"debugfs could not inspect {prefix}{relative}: "
            f"{output.decode('utf-8', errors='replace').strip()}"
        )

    def read(relative: str) -> bytes:
        if not exists(relative):
            raise KeyError(prefix + relative)
        result = debugfs(f"cat {prefix}{relative}")
        if result.returncode != 0:
            raise OSError(
                f"debugfs could not read {prefix}{relative}: "
                f"{result.stderr.decode('utf-8', errors='replace').strip()}"
            )
        return result.stdout

    try:
        if not image.is_file():
            raise OSError(f"rootfs image does not exist: {image}")
        _check_contents(errors, read)
        for relative in STALE_FILES:
            _require(errors, not exists(relative),
                     f"stale or overly broad rootfs entry: {prefix}{relative}")
    except (OSError, subprocess.SubprocessError) as exc:
        errors.append(f"cannot inspect rootfs image {image}: {exc}")
    return errors


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("source", "archive", "rootfs"))
    parser.add_argument("target", type=Path,
                        help="scaffold directory, device_davinci.tar.xz, or rootfs.img")
    args = parser.parse_args(argv[1:])

    if args.mode == "source":
        errors = check_source(args.target)
    elif args.mode == "archive":
        errors = check_archive(args.target)
    else:
        errors = check_rootfs(args.target)
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1

    print(f"OK: davinci overlay checks passed ({args.mode}: {args.target})")
    print("Structural check only; overlay mounts and hardware behavior need device testing.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
