FROM ros:humble
ARG USERNAME=ros2user
ARG USER_UID=1000
ARG USER_GID=$USER_UID

# Create the user
RUN groupadd --gid $USER_GID $USERNAME
RUN useradd --uid $USER_UID --gid $USER_GID -m $USERNAME

# Add sudo support
RUN apt-get -y update
RUN apt-get install -y sudo
RUN echo $USERNAME ALL=\(root\) NOPASSWD:ALL > /etc/sudoers.d/$USERNAME
RUN chmod 0440 /etc/sudoers.d/$USERNAME
RUN apt-get update && apt-get upgrade -y

# Install a few important dependencies
RUN apt-get install -y \
    ament-cmake \
    ccls \
    python3-colcon-common-extensions \
    python3-pip \
    vim \
    nano \
    clang \
    clang-format \
    clang-tidy \
    ros-humble-turtlesim \
    ros-humble-demo-nodes-cpp \
    ros-humble-teleop-twist-keyboard \
    ros-humble-rqt*

RUN pip install smbus2

RUN echo "source /opt/ros/humble/setup.bash" >> /home/$USERNAME/.bashrc

# RUN echo "if [ -f /home/ws/install/setup.bash ]; then source /home/ws/install/setup.bash; fi" >> /home/$USERNAME/.bashrc
RUN echo "source /home/ws/install/setup.bash" >> /home/$USERNAME/.bashrc

ENV SHELL /bin/bash

RUN mkdir -p /home/ws && chown -R ${USER_UID}:${USER_GID} /home/ws

# Set the default user
USER $USERNAME
CMD ["/bin/bash"]
