#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

from my_service_interfaces.srv import SetVelocity

class VelocityServiceServer(Node):
    def __init__(self):
        super().__init__('velocity_service_server')

        self.srv = self.create_service(srv_name="set_velocity", srv_type=SetVelocity, callback=self.srv_cb)

        self.pub = self.create_publisher(msg_type=Twist, topic="/turtle1/cmd_vel", qos_profile=10)

        self.get_logger().info("Server started.")

    def srv_cb(self, request, response):
        linear = request.linear
        angular = request.angular

        self.get_logger().info(f"Received linear={linear:.2f}, angular={angular:.2f}")

        twist_msg = Twist()
        twist_msg.linear.x = float(linear)
        twist_msg.angular.z = float(angular)
        self.pub.publish(twist_msg)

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
