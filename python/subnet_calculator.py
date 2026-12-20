"""Subnet calculator: the bitwise maths behind IPv4 subnetting.

Usage: python subnet_calculator.py 192.168.10.77/26
"""
import sys


def to_int(ip):
    parts = ip.split(".")
    if len(parts) != 4 or not all(p.isdecimal() and int(p) <= 255 for p in parts):
        raise ValueError(f"invalid IPv4 address: {ip}")
    value = 0
    for part in parts:
        value = (value << 8) | int(part)
    return value


def to_ip(value):
    return ".".join(str((value >> shift) & 255) for shift in (24, 16, 8, 0))


def subnet(cidr):
    ip, _, prefix = cidr.partition("/")
    if not prefix.isdecimal() or int(prefix) > 32:
        raise ValueError("prefix must be between /0 and /32")
    prefix = int(prefix)
    # A /26 mask is 26 ones followed by 6 zeros.
    mask = (0xFFFFFFFF << (32 - prefix)) & 0xFFFFFFFF
    network = to_int(ip) & mask                    # host bits cleared
    last = network | (~mask & 0xFFFFFFFF)          # host bits all set
    # /31 (point-to-point) and /32 (single host) reserve no addresses.
    reserved = 0 if prefix >= 31 else 1
    return {
        "mask": to_ip(mask),
        "network": to_ip(network),
        "last address": to_ip(last),
        "first host": to_ip(network + reserved),
        "last host": to_ip(last - reserved),
        "usable hosts": last - network + 1 - 2 * reserved,
    }


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        for name, value in subnet(sys.argv[1]).items():
            print(f"{name:>13}: {value}")
    except ValueError as error:
        sys.exit(str(error))
