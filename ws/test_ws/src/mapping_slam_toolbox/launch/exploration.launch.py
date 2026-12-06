import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
from launch.conditions import IfCondition

def generate_launch_description():
    explore_lite_launch_file = PathJoinSubstitution(
        [FindPackageShare("explore_lite"),
         "launch",
         "explore.launch.py"
        ]
    )

    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    nav2_params_file = LaunchConfiguration('nav2_params_file')
    explore_params_file = LaunchConfiguration('explore_params_file')
    use_rviz = LaunchConfiguration('use_rviz', default='true')

    declare_nav2_params_file_cmd = DeclareLaunchArgument(
        'nav2_params_file',
        default_value=PathJoinSubstitution([FindPackageShare("mapping_slam_toolbox"), 'config', 'navigation.yaml']),
        description='Full path to the ROS2 parameters file to use for all launched nodes',
    )

    declare_explore_params_cmd = DeclareLaunchArgument(
        'explore_params_file',
        default_value=PathJoinSubstitution(
            [FindPackageShare("mapping_slam_toolbox"), 'config', 'explore.yaml']),
        description='Params explore_lite',
    )

    declare_use_sim_time_cmd = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation (Gazebo) clock if true')

    slam_launch_file = PathJoinSubstitution(
        [FindPackageShare("mapping_slam_toolbox"),
         "launch",
         "mapping_with_slam_toolbox.launch.py"
        ]
    )

    slam_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(slam_launch_file),
        launch_arguments={'use_sim_time': use_sim_time}.items(),
    )

    nav2_bringup_launch_file = PathJoinSubstitution(
        [FindPackageShare("nav2_bringup"),
         "launch",
         "navigation_launch.py"
        ]
    )
    
    nav2_bringup_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(nav2_bringup_launch_file),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'params_file': nav2_params_file,
        }.items(),
    )

    explore_lite_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([explore_lite_launch_file]),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'params_file' : explore_params_file
        }.items(),
    )


    rviz_config_dir = os.path.join(
        get_package_share_directory('mapping_slam_toolbox'),
        'rviz',
        'explore.rviz'
        )
    
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config_dir],
        parameters=[{'use_sim_time': use_sim_time}],
        condition=IfCondition(use_rviz),
        output='screen'
        )


    return LaunchDescription(
        [

            declare_nav2_params_file_cmd,
            declare_explore_params_cmd,
            declare_use_sim_time_cmd,
            rviz_node,
            slam_launch,
            nav2_bringup_launch,
            explore_lite_launch,
        ]
    )
