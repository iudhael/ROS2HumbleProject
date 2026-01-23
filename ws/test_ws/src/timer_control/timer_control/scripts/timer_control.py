#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.time import Time
from rclpy.duration import Duration
from interfaces.srv import TimerControl
from geometry_msgs.msg import Twist
import time

class TimedCommandPublisher(Node):
    def __init__(self):
        super().__init__('TimedCommandPublisher')
        self.declare_parameter('command_topic', '/cmd_vel')
        self.declare_parameter('default_duration', 5.0)
        self.declare_parameter('default_linear_angular_speed', [0.5,0.0])
        #self.declare_parameter('default_angular_speed', 0.0)

        self.command_topic = self.get_parameter('command_topic').value
        self.default_duration = self.get_parameter('default_duration').value
        self.default_linear_angular_speed = self.get_parameter('default_linear_angular_speed').value
        #self.default_angular_speed = self.get_parameter('default_angular_speed').value

        self.noeud_service = self.create_service(TimerControl, 'command_service', self.command_callback)
        self.cmd_publisher = self.create_publisher(Twist, self.command_topic, 1)

        self.is_active = False
        self.get_logger().info("TimedCommandPublisher ready. Call '/command_topic' to start a command.")
        current_time = self.get_clock().now()
        self.get_logger().info(f"Current time: {current_time.seconds()} seconds")
        future_time = current_time + rclpy.duration.Duration(seconds=50)
        self.get_logger().info(f"Future time (current + 50 seconds): {future_time.seconds()} seconds")



    def command_callback(self, request, response):
        if self.is_active:
            response.success = False
            response.reponse = "A command is already active."
            self.get_logger().warn("Cannot start a new command. One is already active.")
            return response

        duree = request.t if request.t > 0 else self.default_duration
        linear_speed = request.cmd_data[0] if request.cmd_data[0] != 0 else self.default_linear_angular_speed[0]
        angular_speed = request.cmd_data[1] if request.cmd_data[1] != 0 else self.default_linear_angular_speed[1]

        self.CommandPublisher(duree, linear_speed, angular_speed )
        response.success = True
        response.reponse = "Command executed successfully."
        return response

    def CommandPublisher(self, tps, cmd1, cmd2):
        #start_time = Time()
        start_time = time.time()
        #print(start_time)
        message = Twist()
        message.linear.x = cmd1
        message.angular.z = cmd2
        self.get_logger().info(f"Publishing command for {tps:.2f} seconds.")
        self.is_active = True

        #while Duration(nanoseconds=(rclpy.time.Time().nanoseconds - start_time.nanoseconds)) < Duration(nanoseconds=tps):

        while (start_time + tps) >= time.time() :
            self.cmd_publisher.publish(message)
            time.sleep(0.1)

        self.stop_command()

    def stop_command(self):
        stop_cmd = Twist()
        stop_cmd.linear.x = 0.0
        stop_cmd.angular.z = 0.0

        self.cmd_publisher.publish(stop_cmd)
        self.get_logger().info("Command stopped.")
        self.is_active = False
        

        
def main():
    rclpy.init()
    node = TimedCommandPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

    
