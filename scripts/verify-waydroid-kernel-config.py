#!/usr/bin/env python3
"""Check davinci's Waydroid kernel configuration structurally.

``fragment`` checks the patch input.  ``merged`` checks the actual kernel
``.config`` produced by the build.  This is deliberately not a Waydroid runtime
test: a successful build cannot prove that an Android image, Binder devices,
networking, graphics, or hardware HALs work on the phone.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


BINDER_DEVICES = (
    'CONFIG_ANDROID_BINDER_DEVICES="binder,hwbinder,vndbinder,'
    'anbox-binder,anbox-hwbinder,anbox-vndbinder"'
)

# These are the options introduced or required by the Waydroid patch.  Keep
# DEBUG_FS here because SW_SYNC depends on it in this 4.14 kernel.
FRAGMENT_ENABLED = (
    "CONFIG_SYNC_FILE",
    "CONFIG_SW_SYNC",
    "CONFIG_DEBUG_FS",
    "CONFIG_BRIDGE_NETFILTER",
    "CONFIG_NETFILTER_XT_MATCH_ADDRTYPE",
    "CONFIG_NET_CLS_CGROUP",
    "CONFIG_CGROUP_NET_CLASSID",
    "CONFIG_NETFILTER_XT_TARGET_CHECKSUM",
)

# Check dependencies and the container facilities as well as the new delta.
# In particular, do not require SW_SYNC_USER: this kernel does not define it.
# BinderFS is checked as disabled below: with it enabled, this binder.c does
# not create the static plain/anbox device nodes used by Halium and Waydroid.
MERGED_ENABLED = FRAGMENT_ENABLED + (
    "CONFIG_ANDROID",
    "CONFIG_ANDROID_BINDER_IPC",
    "CONFIG_ASHMEM",
    "CONFIG_ION",
    "CONFIG_DMA_SHARED_BUFFER",
    "CONFIG_PSI",
    "CONFIG_BLK_DEV_LOOP",
    "CONFIG_EXT4_FS",
    "CONFIG_EXT4_FS_POSIX_ACL",
    "CONFIG_NAMESPACES",
    "CONFIG_USER_NS",
    "CONFIG_IPC_NS",
    "CONFIG_PID_NS",
    "CONFIG_NET_NS",
    "CONFIG_UTS_NS",
    "CONFIG_CGROUPS",
    "CONFIG_CGROUP_DEVICE",
    "CONFIG_CGROUP_FREEZER",
    "CONFIG_CGROUP_PIDS",
    "CONFIG_MEMCG",
    "CONFIG_BLK_CGROUP",
    "CONFIG_OVERLAY_FS",
    "CONFIG_BRIDGE",
    "CONFIG_VETH",
    "CONFIG_TUN",
    "CONFIG_IPV6",
    "CONFIG_NF_CT_NETLINK",
    "CONFIG_NF_NAT",
    "CONFIG_NF_NAT_MASQUERADE_IPV4",
    "CONFIG_IP_NF_NAT",
    "CONFIG_IP_NF_TARGET_MASQUERADE",
)

_ASSIGNMENT = re.compile(
    r"^(?:# )?(CONFIG_[A-Z0-9_]+)(?:=(.*)| is not set)\s*$"
)


def _entries(text: str) -> dict[str, list[tuple[int, str, str]]]:
    entries: dict[str, list[tuple[int, str, str]]] = {}
    for number, line in enumerate(text.splitlines(), 1):
        match = _ASSIGNMENT.match(line)
        if match is None:
            continue
        symbol, value = match.group(1), match.group(2)
        if value is None:
            value = "n"
        entries.setdefault(symbol, []).append((number, value, line))
    return entries


def _check(text: str, label: str, enabled: tuple[str, ...],
           values: dict[str, str]) -> list[str]:
    entries = _entries(text)
    errors: list[str] = []
    for symbol in enabled:
        found = entries.get(symbol, [])
        if len(found) != 1 or found[0][1] != "y":
            actual = "; ".join(
                f"line {number}: {line}" for number, _, line in found
            ) or "missing"
            errors.append(f"{label}: {symbol} must occur once as =y ({actual})")
    for symbol, expected in values.items():
        found = entries.get(symbol, [])
        if len(found) != 1 or found[0][1] != expected:
            actual = "; ".join(
                f"line {number}: {line}" for number, _, line in found
            ) or "missing"
            errors.append(
                f"{label}: {symbol} must occur once as {expected} ({actual})"
            )
    return errors


def check(path: Path, mode: str) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        return [f"cannot read {mode} config {path}: {exc}"]

    if mode == "fragment":
        return _check(
            text,
            str(path),
            FRAGMENT_ENABLED,
            {
                "CONFIG_ANDROID_BINDERFS": "n",
                "CONFIG_ANDROID_BINDER_DEVICES": BINDER_DEVICES.split("=", 1)[1],
            },
        )
    return _check(
        text,
        str(path),
        MERGED_ENABLED,
        {
            "CONFIG_ANDROID_BINDERFS": "n",
            "CONFIG_ANDROID_BINDER_DEVICES": BINDER_DEVICES.split("=", 1)[1],
        },
    )


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("fragment", "merged"))
    parser.add_argument("target", type=Path,
                        help="halium.config fragment or merged kernel .config")
    args = parser.parse_args(argv[1:])

    errors = check(args.target, args.mode)
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1

    print(f"OK: Waydroid {args.mode} kernel configuration checks passed "
          f"({args.target})")
    print("Structural check only; Waydroid runtime and Android image "
          "compatibility require device testing.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
