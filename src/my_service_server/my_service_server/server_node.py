#!/usr/bin/env python3

import rclpy
from rclpy.node import Node

from my_service_interfaces.srv import SetVelocity

class VelocityServiceServer(Node):
    def __init__(self):
        super().__init__('velocity_service_server')

        self.srv = self.create_service(srv_name="set_velocity", srv_type=SetVelocity, callback=self.srv_cb)

        self.get_logger().info("Server started.")

    def srv_cb(self, request, response):
        linear = request.linear
        angular = request.angular

        self.get_logger().info(f"Received linear={linear:.2f}, angular={angular:.2f}")

        response.success = True
        response.message = f"Accepted linear={linear:.2f}, angular={angular:.2f}"

        return response

def main(args=None):
    rclpy.init(args=args)
    node = VelocityServiceServer()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()
