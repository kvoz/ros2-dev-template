#!/usr/bin/env python3

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node

class TurtleMover(Node):
    def __init__(self):
        super().__init__("turtle_mover")

        self.pub = self.create_publisher(topic='/turtle1/cmd_vel', msg_type=Twist, qos_profile=10)

        timer_period = 0.5

        self.timer = self.create_timer(timer_period_sec=timer_period, callback=self._publish_data)

        self.twist_msg = Twist()
        self.twist_msg.linear.x = 5.0
        self.twist_msg.angular.z = 1.0

    def _publish_data(self):
        self.pub.publish(self.twist_msg)
        self.get_logger().info(f"Publishing moving data: {self.twist_msg}")

def main(args=None):
    rclpy.init(args=args)
    node = TurtleMover()
    rclpy.spin(node)

    # On exit
    node.destroy_node()
    rclpy.shutdown()

if __name__ == "__main__":
    main()
