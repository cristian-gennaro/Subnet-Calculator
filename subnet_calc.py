#!/usr/bin/env python3
"""
Subnet Calculator - a CompTIA Network+ practice project.

Features:
  * Subnet details for any IPv4 address in CIDR or dotted-mask form
  * Address class and private/public detection
  * VLSM planner: split a network into subnets sized by host count

Uses only the Python standard library.
"""

import argparse
import ipaddress
import math
import sys


def address_class(ip: ipaddress.IPv4Address) -> str:
    """Return the classful address class (A-E) of an IPv4 address."""
    first = int(str(ip).split(".")[0])
    if first < 128:
        return "A"
    if first < 192:
        return "B"
    if first < 224:
        return "C"
    if first < 240:
        return "D (Multicast)"
    return "E (Experimental)"


def address_type(ip: ipaddress.IPv4Address) -> str:
    """Describe what kind of address this is."""
    if ip.is_loopback:
        return "Loopback"
    if ip.is_link_local:
        return "Link-local (APIPA)"
    if ip.is_multicast:
        return "Multicast"
    if ip.is_private:
        return "Private (RFC 1918)"
    return "Public"


def subnet_info(address: str) -> dict:
    """
    Calculate subnet details.

    `address` may be '192.168.1.10/24' or '192.168.1.10 255.255.255.0'.
    """
    address = address.strip().replace(" ", "/")
    iface = ipaddress.IPv4Interface(address)
    net = iface.network
    prefix = net.prefixlen

    if prefix == 32:
        first = last = net.network_address
        usable = 1
    elif prefix == 31:  # point-to-point links (RFC 3021)
        first, last = net.network_address, net.broadcast_address
        usable = 2
    else:
        first = net.network_address + 1
        last = net.broadcast_address - 1
        usable = net.num_addresses - 2

    return {
        "ip_address": str(iface.ip),
        "cidr": f"/{prefix}",
        "subnet_mask": str(net.netmask),
        "wildcard_mask": str(net.hostmask),
        "network_address": str(net.network_address),
        "broadcast_address": str(net.broadcast_address),
        "first_host": str(first),
        "last_host": str(last),
        "total_addresses": net.num_addresses,
        "usable_hosts": usable,
        "address_class": address_class(iface.ip),
        "address_type": address_type(iface.ip),
        "binary_mask": ".".join(f"{int(o):08b}" for o in str(net.netmask).split(".")),
    }


def prefix_for_hosts(hosts: int) -> int:
    """Smallest prefix length that fits `hosts` usable hosts."""
    if hosts < 1:
        raise ValueError("Host count must be at least 1")
    host_bits = math.ceil(math.log2(hosts + 2))
    return 32 - host_bits


def vlsm(network: str, requirements: list) -> list:
    """
    Split `network` into subnets using VLSM.

    `requirements` is a list of (name, hosts_needed) tuples.
    Largest subnets are allocated first to avoid wasted space.
    """
    parent = ipaddress.IPv4Network(network, strict=False)
    ordered = sorted(requirements, key=lambda r: r[1], reverse=True)
    next_addr = parent.network_address
    results = []

    for name, hosts in ordered:
        prefix = prefix_for_hosts(hosts)
        subnet = ipaddress.IPv4Network(f"{next_addr}/{prefix}", strict=False)
        # Align to a valid boundary for this prefix
        if subnet.network_address < next_addr:
            subnet = ipaddress.IPv4Network(
                f"{int(subnet.network_address) + subnet.num_addresses}/{prefix}"
            )
        if not subnet.subnet_of(parent):
            raise ValueError(
                f"Not enough space in {parent} for '{name}' ({hosts} hosts)"
            )
        info = subnet_info(str(subnet))
        info["name"] = name
        info["hosts_needed"] = hosts
        results.append(info)
        next_addr = subnet.broadcast_address + 1

    return results


def print_info(info: dict) -> None:
    labels = [
        ("IP Address", "ip_address"),
        ("CIDR", "cidr"),
        ("Subnet Mask", "subnet_mask"),
        ("Binary Mask", "binary_mask"),
        ("Wildcard Mask", "wildcard_mask"),
        ("Network Address", "network_address"),
        ("Broadcast Address", "broadcast_address"),
        ("First Usable Host", "first_host"),
        ("Last Usable Host", "last_host"),
        ("Total Addresses", "total_addresses"),
        ("Usable Hosts", "usable_hosts"),
        ("Address Class", "address_class"),
        ("Address Type", "address_type"),
    ]
    width = max(len(l) for l, _ in labels)
    print()
    for label, key in labels:
        print(f"  {label:<{width}} : {info[key]}")
    print()


def print_vlsm(rows: list, network: str) -> None:
    header = f"{'Name':<14}{'Need':>6}{'Have':>7}  {'Network':<19}{'Mask':<17}{'Host Range':<33}{'Broadcast'}"
    print(f"\nVLSM plan for {network}\n")
    print(header)
    print("-" * len(header))
    for r in rows:
        rng = f"{r['first_host']} - {r['last_host']}"
        print(
            f"{r['name']:<14}{r['hosts_needed']:>6}{r['usable_hosts']:>7}  "
            f"{r['network_address'] + r['cidr']:<19}{r['subnet_mask']:<17}{rng:<33}{r['broadcast_address']}"
        )
    print()


def parse_requirements(items: list) -> list:
    """Turn ['Sales=50', 'IT=20'] into [('Sales', 50), ('IT', 20)]."""
    reqs = []
    for item in items:
        if "=" not in item:
            raise ValueError(f"Use NAME=HOSTS format, got '{item}'")
        name, hosts = item.split("=", 1)
        reqs.append((name, int(hosts)))
    return reqs


def interactive() -> None:
    print("=== Subnet Calculator ===")
    print("1) Subnet details\n2) VLSM planner")
    choice = input("Choose 1 or 2: ").strip()
    try:
        if choice == "1":
            print_info(subnet_info(input("Enter IP (e.g. 192.168.1.10/24): ")))
        elif choice == "2":
            net = input("Enter network (e.g. 192.168.10.0/24): ").strip()
            raw = input("Enter subnets as NAME=HOSTS separated by spaces: ").split()
            print_vlsm(vlsm(net, parse_requirements(raw)), net)
        else:
            print("Invalid choice.")
    except ValueError as e:
        print(f"Error: {e}")


def main() -> None:
    parser = argparse.ArgumentParser(description="IPv4 subnet calculator and VLSM planner")
    parser.add_argument("address", nargs="?", help="IP in CIDR form, e.g. 10.0.0.5/26")
    parser.add_argument("--vlsm", nargs="+", metavar="NAME=HOSTS",
                        help="Split ADDRESS into subnets, e.g. --vlsm Sales=50 IT=20")
    args = parser.parse_args()

    if not args.address:
        interactive()
        return

    try:
        if args.vlsm:
            print_vlsm(vlsm(args.address, parse_requirements(args.vlsm)), args.address)
        else:
            print_info(subnet_info(args.address))
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
