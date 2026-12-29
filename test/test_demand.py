"""Run after sourcing a Humble build, on a private ROS graph."""
import signal
import subprocess
import time
import unittest
from pathlib import Path

import rclpy
from ament_index_python.packages import get_package_prefix
from nav_msgs.msg import Odometry
from rclpy.qos import qos_profile_sensor_data


class DemandTest(unittest.TestCase):
    def test_idle_resume_and_double_interrupt(self):
        package = "direct_lidar_inertial_odometry"
        binary = Path(get_package_prefix(package)) / "lib" / package / "dlio_odom_node"
        rclpy.init()
        self.addCleanup(rclpy.shutdown)
        client = rclpy.create_node("demand_test")
        self.addCleanup(client.destroy_node)
        proc = subprocess.Popen([str(binary), "--ros-args", "-p", "publish/onDemand:=true"])
        try:
            for _ in range(2):
                samples = []
                sub = client.create_subscription(Odometry, "odom", samples.append,
                                                 qos_profile_sensor_data)
                deadline = time.monotonic() + 6
                while len(samples) < 3 and time.monotonic() < deadline:
                    self.assertIsNone(proc.poll())
                    rclpy.spin_once(client, timeout_sec=0.1)
                self.assertGreaterEqual(len(samples), 3)
                client.destroy_subscription(sub)
                time.sleep(0.15)
            proc.send_signal(signal.SIGINT)
            proc.send_signal(signal.SIGINT)
            self.assertEqual(proc.wait(timeout=4), 0)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()


if __name__ == "__main__":
    unittest.main()
