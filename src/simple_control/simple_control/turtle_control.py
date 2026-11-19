#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose

import math

class TurtlePosFollower(Node):
    def __init__(self):
        super().__init__('turtle_pos_follower')

        self.sub = self.create_subscription(msg_type=Pose, topic='/turtle1/pose', callback=self.sub_cb, qos_profile=10)

        self.pub = self.create_publisher(msg_type=Twist, topic='/turtle1/cmd_vel', qos_profile=10)

        self.current_pose = Pose()

        self.timer_period = 0.1
        self.timer = self.create_timer(timer_period_sec=self.timer_period, callback=self.control_loop)

        self.x_goal = 0.
        self.y_goal = 0.

        self.linear_k = 1.0
        self.angular_k = 1.0

        self.dist_tolerance = 0.01

        self.reached = False
        self.unreachable = False

        self.last_dist =  float('inf')
        self.last_progress_time = self.get_clock().now().nanoseconds
        self.no_progress_limit = 2.0

    def set_goal(self, x: float, y: float) -> None:
        self.x_goal = x
        self.y_goal = y

        self.reached = False
        self.unreachable = False

        self.last_dist = float('inf')
        self.last_progress_time = self.get_clock().now().nanoseconds

    def control_loop(self) -> None:
        if self.reached or self.unreachable:
            return

        dx = self.x_goal - self.current_pose.x
        dy = self.y_goal - self.current_pose.y
        dist = math.sqrt(dx**2 + dy**2)

        if dist < self.dist_tolerance:
            self.reached = True
            self.stop_moving()
            self.get_logger().info('Goal reached!')
            return

        # Check is object moving
        curr_time = self.get_clock().now().nanoseconds
        if dist < self.last_dist - 0.001:
            # Is moving
            self.last_progress_time = curr_time
            self.last_dist = dist
        else:
            # Not moving
            time_no_progress = (curr_time - self.last_progress_time) / 1e9

            if time_no_progress > self.no_progress_limit:
                self.stop_moving()
                self.unreachable = True
                self.get_logger().warn("Goal unreachable, stopping.")
                return

        # P-control
        desire_angle = math.atan2(dy, dx)
        angle_err = desire_angle - self.current_pose.theta
        angle_err = math.atan2(math.sin(angle_err), math.cos(angle_err))

        twist = Twist()
        twist.linear.x = min(self.linear_k * dist, 2.0)
        twist.angular.z = max(min(self.angular_k * angle_err, 2.0), -2.0)

        self.pub.publish(twist)

    def sub_cb(self, msg: Pose) -> None:
        self.current_pose = msg

    def stop_moving(self) -> None:
        twist = Twist()
        twist.linear.x = 0.
        twist.angular.z = 0.
        self.pub.publish(twist)

def main(args=None):
    rclpy.init(args=args)
    node = TurtlePosFollower()

    try:
        while rclpy.ok():
            user_input = input("\nEnter x and y (or q for exit): ")

            if not user_input:
                continue

            if user_input.lower() == 'q':
                break

            coords = user_input.split()
            if len(coords) != 2:
                print("Wrong number of arguments")
                continue

            try:
                x_goal = float(coords[0])
                y_goal = float(coords[1])
            except ValueError:
                print("Wrong value of arguments")
                continue

            node.set_goal(x_goal, y_goal)
            node.get_logger().info(f"Moving to {x_goal:.2f} and {y_goal:.2f}")

            # Moving process
            while rclpy.ok() and not node.reached and not node.unreachable:
                rclpy.spin_once(node, timeout_sec=0.1)

            if node.reached:
                print("Done.")
            elif node.unreachable:
                print("Unreachable.")
            else:
                print("Object stopped.")
                break

    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()

if __name__ == "__main__":
    main()
