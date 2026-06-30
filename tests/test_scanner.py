import unittest
from unittest.mock import patch
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from scanner import find_idle_elastic_ips, find_stopped_ec2, find_unattached_ebs


class TestAWSCostOptimizer(unittest.TestCase):

    @patch("scanner.ec2")
    def test_find_idle_elastic_ips_detects_unassociated(self, mock_ec2):
        mock_ec2.describe_addresses.return_value = {
            "Addresses": [
                {"AllocationId": "eip-123", "PublicIp": "1.2.3.4", "Tags": []},
            ]
        }
        result = find_idle_elastic_ips()
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["IP"], "1.2.3.4")
        self.assertEqual(result[0]["Resource"], "Elastic IP")

    @patch("scanner.ec2")
    def test_find_idle_elastic_ips_skips_associated(self, mock_ec2):
        mock_ec2.describe_addresses.return_value = {
            "Addresses": [
                {"AllocationId": "eip-456", "PublicIp": "5.6.7.8",
                 "AssociationId": "assoc-1", "Tags": []},
            ]
        }
        result = find_idle_elastic_ips()
        self.assertEqual(len(result), 0)

    @patch("scanner.ec2")
    def test_no_stopped_ec2_returns_empty(self, mock_ec2):
        mock_ec2.describe_instances.return_value = {"Reservations": []}
        result = find_stopped_ec2()
        self.assertEqual(len(result), 0)

    @patch("scanner.ec2")
    def test_no_unattached_ebs_returns_empty(self, mock_ec2):
        mock_ec2.describe_volumes.return_value = {"Volumes": []}
        result = find_unattached_ebs()
        self.assertEqual(len(result), 0)


if __name__ == "__main__":
    unittest.main()