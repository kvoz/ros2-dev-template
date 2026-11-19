#!/usr/bin/env python3
import signal
import sys
from types import FrameType

import rclpy
from rclpy.node import Node

from my_custom_interface.msg import Numbers


class NumberPublisherNode(Node):
    def __init__(self) -> None:
        super().__init__("number_publisher")

        self.pub = self.create_publisher(
            msg_type=Numbers,
            topic="numbers_topic",
            qos_profile=10,
        )

        self.shutdown_called = False

        self.get_logger().info("Number publisher node started.")

        # Bind Ctrl+C signal
        signal.signal(signal.SIGINT, self._int_signal_handler)

    def publish_numbers(self) -> None:
        """Взаимодействие с пользователем и публикация в топик."""
        try:
            while rclpy.ok():
                user_input = input("Enter a and b ('0 0' or 'q' for exit) ").strip()

                if user_input.lower() == "q":
                    self.get_logger().info("Number publisher node closed.")

                a, b = map(int, user_input.split())

                msg = Numbers()
                msg.a = a
                msg.b = b

                self.pub.publish(msg)
                self.get_logger().info(f"Published numbers: a={a}, b={b}")

        except (ValueError, EOFError):
            self.get_logger().warn("Incorrect input, try again")
        finally:
            self.shutdown()

    def shutdown(self) -> None:
        """Выключение ноды."""
        if not self.shutdown_called:
            self.shutdown_called = True

            if rclpy.ok():
                self.get_logger().info("Number publisher node closing...")

            self.destroy_node()

            if rclpy.ok():
                rclpy.shutdown()

    def _int_signal_handler(self, signum: int, frame: FrameType | None) -> None:  # noqa: ARG002
        if not self.shutdown_called:
            self.get_logger().info("Number publisher node closing by Ctrl+C...")

        self.shutdown()
        sys.exit(0)


def main(args=None) -> None:  # noqa: ANN001
    """Точка входа."""
    rclpy.init(args=args)
    node = NumberPublisherNode()

    try:
        node.publish_numbers()
    finally:
        node.shutdown()


if __name__ == "__main__":
    main()
