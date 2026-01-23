from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    params_file = LaunchConfiguration('params_file')

    explore_lite_launch_file = PathJoinSubstitution(
        [FindPackageShare("explore_lite"),
         "launch",
         "explore.launch.py"
        ]
    )

    slam_launch_file = PathJoinSubstitution(
        [FindPackageShare("mapping_slam_toolbox"),
         "launch",
         "mapping_with_slam_toolbox.launch.py"
        ]
    )

    nav2_bringup_launch_file = PathJoinSubstitution(
        [FindPackageShare("nav2_bringup"),
         "launch",
         "navigation_launch.py"
        ]
    )
    
    slam_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(slam_launch_file),
        launch_arguments={'use_sim_time': use_sim_time}.items(),
    )

    nav2_bringup_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(nav2_bringup_launch_file),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'params_file': params_file,
        }.items(),
    )

    explore_lite_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([explore_lite_launch_file]),
        launch_arguments={
            'use_sim_time': use_sim_time,
        }.items(),
    )
    


    return LaunchDescription(
        [
            DeclareLaunchArgument(
                'params_file',
                default_value=PathJoinSubstitution([FindPackageShare("mapping_slam_toolbox"), 'config', 'explore.yaml']),
                description='Full path to the ROS2 parameters file to use for all launched nodes',
            ),
            DeclareLaunchArgument(
                'use_sim_time',
                default_value='false',
                description='Use simulation (Gazebo) clock if true'),

            slam_launch,
            nav2_bringup_launch,
            explore_lite_launch,
        ]
    )
