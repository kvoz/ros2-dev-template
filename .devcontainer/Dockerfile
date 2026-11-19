FROM osrf/ros:jazzy-desktop

ARG USERNAME=ubuntu
ARG USER_UID=1000
ARG USER_GID=1000

ENV LANG=en_US.UTF-8

SHELL ["/bin/bash", "-c"]

RUN apt-get update && apt-get install -y python3-colcon-common-extensions python3-rosdep git vim usbutils iproute2 clang-format && rm -rf /var/lib/apt/lists/*

RUN if ! id ${USERNAME} >/dev/null 2>&1; then \
  useradd -u ${USER_UID} -g ${USER_GID} -G dialout,plugdev --create-home --shell /bin/bash ${USERNAME}; \
  fi \
  && echo "${USERNAME} ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/${USERNAME} \
  && chmod 0440 /etc/sudoers.d/${USERNAME} \
  && touch /home/ubuntu/.bashrc \
  && echo 'source /opt/ros/jazzy/setup.bash' >> /home/ubuntu/.bashrc \
  && chown ubuntu:ubuntu /home/ubuntu/.bashrc

WORKDIR /workspace/robot_ws

RUN echo "source /opt/ros/jazzy/setup.bash" >> /root/.bashrc

USER ${USERNAME}
