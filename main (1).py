import json
import unittest
from datetime import datetime, timezone


def convertFromFormat1(jsonObject):
    """
    Convert Format 1 telemetry data to the unified format.
    
    Format 1 uses:
      - Top-level "deviceID" and "deviceType" fields
      - ISO 8601 timestamp string (e.g. "2021-01-12T10:00:00.000Z")
    
    The unified format requires timestamp in milliseconds since epoch.
    """
    # Parse the ISO timestamp and convert to milliseconds since epoch
    iso_timestamp = jsonObject["timestamp"]
    dt = datetime.fromisoformat(iso_timestamp.replace("Z", "+00:00"))
    timestamp_ms = int(dt.timestamp() * 1000)

    return {
        "deviceID": jsonObject["deviceID"],
        "deviceType": jsonObject["deviceType"],
        "timestamp": timestamp_ms,
        "location": jsonObject["location"],
        "data": jsonObject["data"]
    }


def convertFromFormat2(jsonObject):
    """
    Convert Format 2 telemetry data to the unified format.
    
    Format 2 uses:
      - Nested "device" object with "id" and "type"
      - Timestamp already in milliseconds since epoch (integer)
    """
    return {
        "deviceID": jsonObject["device"]["id"],
        "deviceType": jsonObject["device"]["type"],
        "timestamp": jsonObject["timestamp"],
        "location": jsonObject["location"],
        "data": jsonObject["data"]
    }


class TestConversions(unittest.TestCase):

    def setUp(self):
        """Load all three JSON files before each test."""
        with open("data-1.json") as f:
            self.format1 = json.load(f)
        with open("data-2.json") as f:
            self.format2 = json.load(f)
        with open("data-result.json") as f:
            self.expected = json.load(f)

    def test_format1_conversion(self):
        result = convertFromFormat1(self.format1)
        self.assertEqual(result, self.expected,
                         "Format 1 conversion did not match expected output")

    def test_format2_conversion(self):
        result = convertFromFormat2(self.format2)
        self.assertEqual(result, self.expected,
                         "Format 2 conversion did not match expected output")

    def test_format1_timestamp_is_int(self):
        result = convertFromFormat1(self.format1)
        self.assertIsInstance(result["timestamp"], int,
                              "Timestamp should be an integer (ms since epoch)")

    def test_format2_timestamp_preserved(self):
        result = convertFromFormat2(self.format2)
        self.assertEqual(result["timestamp"], self.format2["timestamp"],
                         "Format 2 timestamp should be passed through unchanged")

    def test_format1_device_fields(self):
        result = convertFromFormat1(self.format1)
        self.assertEqual(result["deviceID"], self.format1["deviceID"])
        self.assertEqual(result["deviceType"], self.format1["deviceType"])

    def test_format2_device_fields(self):
        result = convertFromFormat2(self.format2)
        self.assertEqual(result["deviceID"], self.format2["device"]["id"])
        self.assertEqual(result["deviceType"], self.format2["device"]["type"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
