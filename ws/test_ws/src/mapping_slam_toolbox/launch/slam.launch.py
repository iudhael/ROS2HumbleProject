from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

def generate_launch_description():
    slam_params_file = LaunchConfiguration('slam_params_file')
    use_sim_time = LaunchConfiguration('use_sim_time')

    maze_world_and_robot_path = PathJoinSubstitution(
        [FindPackageShare("maze_solving"),
        "launch",
        "maze_qr.launch.py"])
    
    tekbot_teleop_path = PathJoinSubstitution(
        [FindPackageShare("tekbot_control"),
        "launch",
        "tekbot_teleop_joy.launch.py"]
    )

    slam_params_file_arg = DeclareLaunchArgument(
        'slam_params_file',
        default_value=PathJoinSubstitution(
            [FindPackageShare('mapping_slam_toolbox'), 'config', ('slam.yaml')]
        ),
        description='Full path to the ROS2 parameters file to use for the slam_toolbox node',
    )

    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time', default_value='false', description='Use simulation/Gazebo clock'
    )

    slam_node = Node(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam',
        parameters=[slam_params_file, {'use_sim_time': use_sim_time}],
    )
    #maze_world_and_robot_launch = IncludeLaunchDescription(PythonLaunchDescriptionSource([maze_world_and_robot_path]))
    #tekbot_teleop_launch = IncludeLaunchDescription(PythonLaunchDescriptionSource([tekbot_teleop_path]))

    return LaunchDescription([use_sim_time_arg, slam_params_file_arg, slam_node])#maze_world_and_robot_launch, tekbot_teleop_launch
