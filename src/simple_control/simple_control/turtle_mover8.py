#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class TurtleMover8(Node):
    def __init__(self):
        super().__init__('turtle_mover8')

        self.pub = self.create_publisher(topic='/turtle1/cmd_vel', msg_type=Twist, qos_profile=10)

        self.lin_speed = 2.0
        self.ang_speed = 1.5
        self.half_circle_time = 4.15

        self.msg = Twist()
        self.msg.angular.z = self.ang_speed
        self.msg.linear.x = self.lin_speed

        self.msg_period = 0.1
        self.msg_timer = self.create_timer(timer_period_sec=self.msg_period, callback=self._pub)

        self.start_time = self.get_clock().now().nanoseconds / 1e9
        self.state = 1


    def _pub(self):
        self.msg.linear.x = self.lin_speed

        current_time = self.get_clock().now().nanoseconds / 1e9
        elapsed = current_time - self.start_time

        if self.state == 1:
            self.msg.angular.z = self.ang_speed
            if elapsed > self.half_circle_time:
                self.state = 2
                self.start_time = current_time

        elif self.state == 2:
            self.msg.angular.z = -self.ang_speed
            if elapsed > self.half_circle_time:
                self.state = 1
                self.start_time = current_time

        self.pub.publish(self.msg)
        self.get_logger().info(f"Publish from state {self.state}")

def main(args=None):
    rclpy.init(args=args)
    node = TurtleMover8()
    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()

if __name__ == "__main__":
    main()
