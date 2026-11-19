#!/usr/bin/env python3

import rclpy
from rclpy.node import Node

class SimpleTimerNode(Node):
    def __init__(self):
        super().__init__('simple_timer_node')

        self.timer = self.create_timer(timer_period_sec=1.0, callback=self.tim_cb)
        self.get_logger().info("Timer node created.")

    def tim_cb(self):
        self.get_logger().info("Hello from timer callback.")

def main(args=None):
    rclpy.init(args=args)
    node = SimpleTimerNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()
