#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
import sys

from my_service_interfaces.srv import SetVelocity

class VelocityServiceClient(Node):
    def __init__(self):
        super().__init__('velocity_service_client')

        self.client = self.create_client(srv_name='set_velocity', srv_type=SetVelocity)

        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info("Service /set_velocity not running, waiting...")

    def send_req(self, linear, angular):
        req = SetVelocity.Request()
        req.linear = linear
        req.angular = angular

        future = self.client.call_async(req)
        rclpy.spin_until_future_complete(self, future)

        self.get_logger().info(f"Sending: linear={linear}, angular={angular}")

        if future.result() is not None:
            return future.result()
        else:
            self.get_logger().error("Error calling service")
            return None

def main(args=None):
    rclpy.init(args=args)

    if (len(sys.argv) < 3):
        print("Usage: velocity_client <linear> <angular>")
        sys.exit(1)

    linear = float(sys.argv[1])
    angular = float(sys.argv[2])

    node = VelocityServiceClient()

    response = node.send_req(linear, angular)

    if response:
        print(f"Success: {response.success}, msg: {response.message}")
    else:
        print("No response")

    node.destroy_node()
    rclpy.shutdown()

if __name__ == "__main__":
    main()
