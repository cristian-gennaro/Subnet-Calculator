# IPv4 Subnet Calculator & VLSM Planner

A Python command-line tool that plans IP addressing for a network, the way a network engineer does when setting up an office. I built it while studying for **CompTIA Network+**.

![VLSM planner output](vlsm-demo.png)

---

## The problem

Every device on a network needs an IP address, and a company usually splits its network into smaller pieces called **subnets**, one per department. This keeps traffic organized and makes the network more secure.

Working out those subnets by hand means binary math: which addresses belong to which department, which ones are reserved and where each subnet starts and ends. It's slow, and a single mistake can break connectivity.

## The solution

This tool does the math automatically. You tell it the network and how many devices each department needs, and it builds the full addressing plan in seconds.

## Example scenario

A small company has the network `192.168.10.0/24` and needs:

| Department | Devices needed |
|------------|---------------|
| Sales      | 50 |
| IT         | 20 |
| HR         | 10 |
| WAN link to the internet router | 2 |

Run:

```bash
python3 subnet_calc.py 192.168.10.0/24 --vlsm Sales=50 IT=20 HR=10 WAN=2
```

Result:

| Department | Network | Subnet Mask | Usable Addresses | Broadcast |
|------------|---------|-------------|------------------|-----------|
| Sales | 192.168.10.0/26 | 255.255.255.192 | .1 – .62 (62 hosts) | .63 |
| IT | 192.168.10.64/27 | 255.255.255.224 | .65 – .94 (30 hosts) | .95 |
| HR | 192.168.10.96/28 | 255.255.255.240 | .97 – .110 (14 hosts) | .111 |
| WAN | 192.168.10.112/30 | 255.255.255.252 | .113 – .114 (2 hosts) | .115 |

Each department gets just enough addresses, with no overlap and little waste. The rest of the network (`.116` – `.255`) stays free for future growth.

---

## Features

- **Subnet details** for any IP: network address, broadcast address, usable host range, subnet mask, binary mask and wildcard mask
- **Address detection:** class A–E and type (private, public, loopback, APIPA, multicast)
- **VLSM planner:** splits a network into right-sized subnets for each department
- Accepts `/24` or `255.255.255.0` style input
- Interactive menu for beginners
- Automated tests to check that the math is correct

## How to run it

You only need Python 3. There's nothing else to install.

```bash
# Download the project
git clone https://github.com/YOUR-USERNAME/subnet-calculator.git
cd subnet-calculator

# Look up a single IP address
python3 subnet_calc.py 192.168.1.10/24

# Plan a network for several departments
python3 subnet_calc.py 192.168.10.0/24 --vlsm Sales=50 IT=20 HR=10 WAN=2

# Or use the step-by-step menu
python3 subnet_calc.py
```

## How it works

1. **Read the input** and convert the mask into a prefix length (for example, `255.255.255.0` becomes `/24`).
2. **Calculate the subnet** using Python's built-in `ipaddress` module: the network address, broadcast address and host range.
3. **For VLSM:** sort departments from largest to smallest, find the smallest subnet that fits each one (2ⁿ − 2 ≥ devices needed) and assign the subnets one after another.

Assigning the largest subnets first keeps every subnet on a valid boundary and avoids wasted space.

## Testing

```bash
python3 -m unittest -v
```

The 8 tests check the tool's results against subnetting problems solved by hand, including edge cases like /31 point-to-point links.

## Network+ skills demonstrated

- IPv4 addressing and CIDR notation
- Subnetting and VLSM design
- Private vs. public addressing (RFC 1918), APIPA and loopback
- Wildcard masks (used in Cisco ACLs)
- Network documentation and planning

## What I learned

- How subnet masks, CIDR and binary math connect
- Why VLSM assigns the largest subnets first
- Special cases like /31 links (RFC 3021)
- Writing and testing a real Python tool

## Future improvements

- IPv6 support
- Export plans to CSV or Excel
- A simple web version

## Author
I built it to put my **CompTIA Network+** skills into practice.
**Cristian Gennaro**, CompTIA Network+ certified