from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='rgbt_processor',
            executable='rgbt_subscriber_node',
            name='rgbt_processor_node',
            output='screen',
            parameters=[{'use_sim_time': True}]
        )
    ])
