#!/usr/bin/env python3

import rclpy
from rclpy.action.server import (
    ActionServer,
    CancelResponse,
    GoalResponse,
    ServerGoalHandle,
)
from rclpy.node import Node

from my_action_interface.action import SummCalculate


class SummCalculateActionServer(Node):
    def __init__(self) -> None:
        super().__init__("summ_calculate_action_server")

        self.action_server = ActionServer(
            node=self,
            action_type=SummCalculate,
            action_name="summ_calculate",
            execute_callback=self.execute_callback,
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback,
            handle_accepted_callback=self.handle_accepted_callback,
        )

        self.get_logger().info("Action server created.")

        self.MAX_INT_VALUE = 1000

        self._timer = None
        self._current_goal: ServerGoalHandle | None = None
        self._current_sum = 0
        self._current_step = 0
        self._end = 0
        self._task_is_active = False
        self._task_is_canceled = False

    def cancel_callback(self, goal_handle: ServerGoalHandle) -> GoalResponse:  # noqa: ARG002
        """Вызывается при запросе отмены задачи."""
        self.get_logger().warn("Received cancel request.")
        self._reset_task_state()
        self._task_is_canceled = True
        return CancelResponse.ACCEPT

    def goal_callback(self, goal_request: SummCalculate.Goal) -> GoalResponse:
        """Вызывается при поступлении нового Goal.

        Можно проверить валидность и принять/отклонить.
        """
        self.get_logger().info(f"Goal request: a={goal_request.a}, b={goal_request.b}")

        if self._task_is_active:
            self.get_logger().warn("Server is busy, please wait.")
            return GoalResponse.REJECT

        if goal_request.a > self.MAX_INT_VALUE and goal_request.b > self.MAX_INT_VALUE:
            self.get_logger().error(f"Goal error values: > {self.MAX_INT_VALUE}.")
            return GoalResponse.REJECT
        if goal_request.a > goal_request.b:
            self.get_logger().error("Goal error values: a > b.")
            return GoalResponse.REJECT

        self._task_is_active = True

        self._current_step = goal_request.a
        self._end = goal_request.b

        return GoalResponse.ACCEPT

    def handle_accepted_callback(self, goal_handle: ServerGoalHandle) -> None:
        """Вызывается при принятии цели к исполнению."""
        self.get_logger().info("Goal accepted, start task...")
        self._current_goal = goal_handle
        self._timer = self.create_timer(0.1, self._timer_callback)

    def execute_callback(self, goal_handler: ServerGoalHandle) -> SummCalculate.Result:
        """Вызывается когда задача в статусе Выполняется."""
        result = SummCalculate.Result()

        if self._task_is_canceled:
            result.success = False
            goal_handler.abort()
            self.get_logger().warn("Task was interrupted.")
        else:
            result.success = True
            goal_handler.succeed()
            self.get_logger().info("Task was completed.")

        self._reset_task_state()

        return result

    def _reset_task_state(self) -> None:
        if self._timer:
            self._timer.cancel()
            self._timer = None

        self._current_goal = None
        self._current_sum = 0
        self._current_step = 0
        self._end = 0

        self._task_is_active = False
        self._task_is_canceled = False

        self.get_logger().info("All internals reseted.")

    def _timer_callback(self) -> None:
        if self._current_goal is None or self._current_goal.is_cancel_requested:
            # On cancel
            self.get_logger().info("Task canceled, stopping execution.")
            self._task_is_canceled = True
            self._task_is_active = False
            self._current_goal.abort()
            return

        if self._current_goal.status == 1 and not self._task_is_active:
            self._task_is_active = True
            self.get_logger().info("Task started.")
            # Init task
            self._current_sum = 0
            self._current_step = self._current_goal.request.a
            self._end = self._current_goal.request.b

        if self._current_step > self._end:
            # On correct ending of task
            self.get_logger().info(f"Task done: sum={self._current_sum}")
            self._task_is_active = False
            self._task_is_canceled = False
            self._current_goal.execute()
            return

        # Do processing (one step)
        self._current_sum += self._current_step
        self._current_step += 1

        # Feedback publish
        feedback = SummCalculate.Feedback()
        feedback.left_to_result = self._end - self._current_step + 1
        self._current_goal.publish_feedback(feedback)
        self.get_logger().info(
            f"Current sum={self._current_sum}, steps left {feedback.left_to_result}",
        )


def main(args=None) -> None:  # noqa: ANN001
    """Точка входа."""
    rclpy.init(args=args)
    node = SummCalculateActionServer()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
