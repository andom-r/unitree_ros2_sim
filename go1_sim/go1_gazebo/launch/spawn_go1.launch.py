import os

from ament_index_python.packages import get_package_share_directory

from launch_ros.actions import Node
from launch import LaunchDescription
from launch.substitutions import LaunchConfiguration
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    LogInfo,
    RegisterEventHandler,
    TimerAction,
)
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource

# this is the function launch  system will look for


def generate_launch_description():
    
    world_file_name = LaunchConfiguration('world_file_name')
    urdf_file = LaunchConfiguration('urdf_file')
    controller_delay = LaunchConfiguration('controller_delay')
    

    world_file_name_arg = DeclareLaunchArgument(
        'world_file_name',
        # default_value='my_world.world'
        default_value='room_with_obstecals.world'
    )

    urdf_file_arg = DeclareLaunchArgument(
        'urdf_file',
        default_value='robot_2D_lidar.xacro'
    )

    start_controllers_arg = DeclareLaunchArgument(
        'start_controllers',
        default_value='true',
        description='Automatically start the joint controllers after spawning.'
    )

    controller_delay_arg = DeclareLaunchArgument(
        'controller_delay',
        default_value='2.0',
        description='Seconds to wait after successful spawning before starting controllers.'
    )

    # Position and orientation
    # [X, Y, Z]
    x = 0.0
    y = 0.0
    z = 0.4
    off_set_x = 1.63473
    position = [x - off_set_x, y, z]
    # [Roll, Pitch, Yaw]
    
    orientation = [0.0, 0.0, 0.0]
    # Base Name or robot
    robot_name = "GO1"
    
    start_world = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(
            get_package_share_directory('go1_gazebo'), 'launch'),
            '/start_world.launch.py']),
    launch_arguments={'world_file_name': world_file_name}.items(),
    )
    
    
    # Run the spawner node from the gazebo_ros package. The entity name doesn't really matter if you only have a single robot.
    spawn_robot = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        name='spawn_entity',
        output='screen',
        arguments=['-entity',
                   robot_name,
                   '-x', str(position[0]), '-y', str(position[1]
                                                     ), '-z', str(position[2]),
                   '-R', str(orientation[0]), '-P', str(orientation[1]
                                                        ), '-Y', str(orientation[2]),
                   '-topic', '/robot_description'
                   ]
    )
    

    odom_tf_publisher_node = Node(
        package='go1_navigation',
        executable='nav_tf_publisher',
        name='odom_transform_publisher',
        output='screen'
    )


    launch_ros2_control = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(
            get_package_share_directory('go1_gazebo'), 'launch'),
            '/controllers_go1.launch.py'])
    )

    def launch_controllers_after_spawn(event, context):
        if event.returncode != 0:
            return [LogInfo(msg='GO1 spawning failed; skipping controller startup.')]
        return [
            LogInfo(msg=[
                'GO1 spawned. Starting controllers in ', controller_delay, ' seconds.'
            ]),
            TimerAction(period=controller_delay, actions=[launch_ros2_control]),
        ]

    start_controllers_after_spawn = RegisterEventHandler(
        OnProcessExit(
            target_action=spawn_robot,
            on_exit=launch_controllers_after_spawn,
        ),
        condition=IfCondition(LaunchConfiguration('start_controllers')),
    )

    visualize_robot = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(
            get_package_share_directory('go1_description'), 'launch', 'go1_visualize.launch.py')
            ]),
    launch_arguments={'use_joint_state_publisher': 'False',
                      'use_sim_time': "True",
                      'urdf_file': urdf_file}.items(),
    )
    

    # create and return launch description object
    return LaunchDescription(
        [
            world_file_name_arg,
            urdf_file_arg,
            start_controllers_arg,
            controller_delay_arg,
            start_world,
            visualize_robot,
            start_controllers_after_spawn,
            spawn_robot,
            
            odom_tf_publisher_node,
    
        ]
    )
