from launch_ros.actions import Node
from launch import LaunchDescription

def generate_launch_description():
    RL_calf_controller_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["RL_calf_controller", "-c", "/controller_manager"],
        output="screen"
    )
    return LaunchDescription([RL_calf_controller_spawner])
