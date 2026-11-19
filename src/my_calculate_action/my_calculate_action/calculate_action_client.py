#!/usr/bin/env python3

import rclpy
from rclpy.action.client import ActionClient
from rclpy.node import Node
from rclpy.task import Future

from my_action_interface.action import SummCalculate
from my_custom_interface.msg import Numbers


class SummCalculateActionClient(Node):
    def __init__(self) -> None:
        super().__init__("summ_calculate_action_client")

        self.action_client = ActionClient(
            node=self,
            action_type=SummCalculate,
            action_name="summ_calculate",
        )

        self.goal_handle = None
        self.pending_goal_handle = None

        self.sub = self.create_subscription(
            msg_type=Numbers,
            topic="numbers_topic",
            qos_profile=10,
            callback=self.number_callback,
        )

        self.get_logger().info("Action client started.")

    def number_callback(self, msg: Numbers) -> None:
        """Вызывается при получении сообщения из топика."""
        a = msg.a
        b = msg.b

        if a == 0 and b == 0:
            self.get_logger().info("Cancel command received..")
            self.cancel_goal()
        else:
            self.send_goal(a, b)

    def send_goal(self, a: int, b: int) -> None:
        """Отправка цели для задачи на сервер."""
        goal_msg = SummCalculate.Goal()
        goal_msg.a = a
        goal_msg.b = b

        # Wait for server
        self.action_client.wait_for_server()
        self.get_logger().info(f"Sending goal: a={a}, b={b}")

        # Async sending
        send_goal_future = self.action_client.send_goal_async(
            goal=goal_msg,
            feedback_callback=self.feedback_callback,
        )

        send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future: Future) -> None:
        """Вызывается, когда сервер принял (или отклонил) goal."""
        self.pending_goal_handle = future.result()

        if not self.pending_goal_handle.accepted:
            self.get_logger().info("Task was rejcted.")
            self.goal_handle = None
            return

        self.get_logger().info("Task was accepted.")
        self.goal_handle = self.pending_goal_handle
        self.pending_goal_handle = None

        # Wait for results
        self.get_result_future: Future = self.goal_handle.get_result_async()
        self.get_result_future.add_done_callback(self.get_result_callback)

    def feedback_callback(
        self,
        feedback_msg: SummCalculate.Impl.FeedbackMessage,
    ) -> None:
        """Вызывается при получении feedback от сервера."""
        left_to_result = feedback_msg.feedback.left_to_result
        self.get_logger().info(f"Feedback message: left_to_result={left_to_result}")

    def get_result_callback(self, future: Future) -> None:
        """Вызывается, когда сервер завершил задачу (succeed, abort, cancel)."""
        result = future.result().result

        if result.success:
            self.get_logger().info("Task done successfully.")
        else:
            self.get_logger().warn("Task done non successfully.")

        self.goal_handle = None

    def cancel_goal(self) -> None:
        """Запрос на отмену текущей задачи."""
        if self.goal_handle is None:
            self.get_logger().info("No active task to cancel.")
            return

        self.get_logger().info("Sendin cancel request.")

        cancel_future = self.goal_handle.cancel_goal_async()
        cancel_future.add_done_callback(self.cancel_done)

    def cancel_done(self, future: Future) -> None:
        """Вызывается, когда сервер отменил задачу."""
        cancel_response = future.result()

        if len(cancel_response.goals_canceling) > 0:
            self.get_logger().info("Task was canceled successfully.")
        else:
            self.get_logger().info("Task was not canceled.")

        self.goal_handle = None


def main(args=None) -> None:  # noqa: ANN001
    """Точка входа."""
    rclpy.init(args=args)
    node = SummCalculateActionClient()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
