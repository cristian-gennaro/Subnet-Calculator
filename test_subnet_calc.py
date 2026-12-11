import unittest

from subnet_calc import prefix_for_hosts, subnet_info, vlsm


class TestSubnetInfo(unittest.TestCase):
    def test_class_c_24(self):
        info = subnet_info("192.168.1.10/24")
        self.assertEqual(info["network_address"], "192.168.1.0")
        self.assertEqual(info["broadcast_address"], "192.168.1.255")
        self.assertEqual(info["first_host"], "192.168.1.1")
        self.assertEqual(info["last_host"], "192.168.1.254")
        self.assertEqual(info["usable_hosts"], 254)
        self.assertEqual(info["address_class"], "C")
        self.assertEqual(info["address_type"], "Private (RFC 1918)")

    def test_dotted_mask_input(self):
        info = subnet_info("10.0.0.50 255.255.255.192")
        self.assertEqual(info["cidr"], "/26")
        self.assertEqual(info["network_address"], "10.0.0.0")
        self.assertEqual(info["usable_hosts"], 62)

    def test_wildcard_mask(self):
        self.assertEqual(subnet_info("172.16.5.1/20")["wildcard_mask"], "0.0.15.255")

    def test_point_to_point_31(self):
        self.assertEqual(subnet_info("10.1.1.0/31")["usable_hosts"], 2)

    def test_public_and_apipa(self):
        self.assertEqual(subnet_info("8.8.8.8/32")["address_type"], "Public")
        self.assertEqual(subnet_info("169.254.3.4/16")["address_type"], "Link-local (APIPA)")


class TestVLSM(unittest.TestCase):
    def test_prefix_for_hosts(self):
        self.assertEqual(prefix_for_hosts(50), 26)
        self.assertEqual(prefix_for_hosts(2), 30)
        self.assertEqual(prefix_for_hosts(254), 24)

    def test_vlsm_plan(self):
        plan = vlsm("192.168.10.0/24", [("IT", 20), ("Sales", 50), ("WAN", 2)])
        self.assertEqual([p["name"] for p in plan], ["Sales", "IT", "WAN"])
        self.assertEqual(plan[0]["network_address"] + plan[0]["cidr"], "192.168.10.0/26")
        self.assertEqual(plan[1]["network_address"] + plan[1]["cidr"], "192.168.10.64/27")
        self.assertEqual(plan[2]["network_address"] + plan[2]["cidr"], "192.168.10.96/30")

    def test_vlsm_not_enough_space(self):
        with self.assertRaises(ValueError):
            vlsm("192.168.1.0/26", [("Big", 100)])


if __name__ == "__main__":
    unittest.main()
