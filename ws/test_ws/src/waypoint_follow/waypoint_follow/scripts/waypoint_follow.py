#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from geometry_msgs.msg import PoseWithCovarianceStamped
from std_msgs.msg import Int32
from geometry_msgs.msg import Twist
import time
import math



"""

A = {"position": [1.6791482, 1.4512546], "orientation": [0.0,0.0,0.0,1.0]}
B = {"position": [0.4792116, 1.1389912], "orientation": [0.0,0.0,0.0,1.0]}
C = {"position": [1.1593602, 0.9207957], "orientation": [0.0,0.0,0.0,1.0]}
D = {"position": [2.1491692, 0.6831944], "orientation": [0.0,0.0,0.0,1.0]}
E = {"position": [1.6275177, 0.2336465], "orientation": [0.0,0.0,0.0,1.0]}
F = {"position": [1.4310232, -0.6354708], "orientation": [0.0,0.0,0.0,1.0]}
G = {"position": [0.5725098, -1.2856863], "orientation": [0.0,0.0,0.0,1.0]}
H = {"position": [0.6500000, -2.0050000], "orientation": [0.0,0.0,0.0,1.0]}
I = {"position": [2.500000, 0.0000], "orientation": [0.0,0.0,0.0,1.0]}




yaw1 = 2.0
yaw2 = 0.45
yaw3 = -0.15
yaw4 = -1.05
yaw5 = -1.62
yaw6 = 2.0
yaw7 = 0.75
yaw8 = 1.27
yaw9 = 0.12
yaw10 = -0.58
yawH = -1.57
"""

class WaypointPub(Node):
    def __init__(self):
        super().__init__("WaypointPub")
        Q1 = {"position": [0.4052491, 1.3258411], "orientation": [0.0000, 0.0000, 0.8415, 0.5403]}
        Q2 = {"position": [0.687679, 1.2444347], "orientation": [0.0000, 0.0000, 0.2231, 0.9748]}
        Q3 = {"position": [1.8648907, 1.4238583], "orientation": [0.0000, 0.0000, -0.0749, 0.9972]}
        Q4 = {"position": [0.5739245, 0.9815923], "orientation": [0.0000, 0.0000, -0.5012, 0.8653]}
        Q5 = {"position": [1.6721888, 1.2125246], "orientation": [0.0000, 0.0000, -0.7243, 0.6895]}
        Q6 = {"position": [1.2887515, -0.3334925], "orientation": [0.0000, 0.0000, 0.8415, 0.5403]}
        Q7 = {"position": [1.6581379, -0.4328281], "orientation": [0.0000, 0.0000, 0.3663, 0.9305]}
        Q8 = {"position": [0.6543679, -1.0162676], "orientation": [0.0000, 0.0000, 0.5932, 0.8051]}
        Q9 = {"position": [0.9746115, -1.2366945], "orientation": [0.0000, 0.0000, 0.0600, 0.9982]}
        Q10 = {"position": [1.8642396, -0.9177631], "orientation": [0.0000, 0.0000, -0.2860, 0.9582]}

        H = {"position": [0.6500000, -2.0050000], "orientation": [0.0000, 0.0000, -0.7068, 0.7074]}
        I = {"position": [2.500000, 0.0000], "orientation": [0.0000, 0.0000, -0.7068, 0.7074]}

        #waypoint = [{"position": [x,y], "orientation": [x,y,z,w]}]
        self.waypoint_list = [Q1, H, Q2, H, Q3, H, Q4, H, Q5, H, Q6, H, Q7, H, Q8, H, Q9, H, Q10, H, I]#[{"position": [0.0,0.0], "orientation": [0.0,0.0,0.0,1.0]}, B, I, C, I, D, I, E, I, F, I, G, I, H, I, A]
        self.waypoint_count = 0
        self.waypoint_actif = True
        self.WasteCollector_angle = Int32()

        self.current_point = self.waypoint_list[self.waypoint_count]

        #create pub
        self.pub_cmdVel = self.create_publisher(Twist,'cmd_vel',  10)
        self.waypointPublisher = self.create_publisher(PoseStamped,"/goal_pose", 10)
        self.pub_WasteCollector = self.create_publisher(Int32, "WasteCollector", 10) #controle de l'ouverture du systeme de collecte 
        
        #create sub
        self.amclSubscriber = self.create_subscription(PoseWithCovarianceStamped, "/amcl_pose", self.verify_waypoint_callback, 10)
        
        
        self.timer = self.create_timer(1.0, self.timer_callback)

        self.get_logger().info('Pret !!!')
        #position initiale de la porte du collecteur : ouverte
        self.WasteCollector_angle.data = 90
        for i in range(3): self.pub_WasteCollector.publish(self.WasteCollector_angle)
                



    def timer_callback(self):
        self.commandPublisher(self.current_point)
        if self.waypoint_count < len(self.waypoint_list) and self.waypoint_actif:
            self.commandPublisher(self.current_point)
            self.commandPublisher(self.current_point)
            self.get_logger().info(f"Publication d'un autre point {self.waypoint_count}, {self.current_point}")
            self.waypoint_actif = False



    def commandPublisher(self, current_point):
        self.point = PoseStamped()
        self.point.header.stamp = self.get_clock().now().to_msg()  
        self.point.header.frame_id = "map" 
        self.point.pose.position.x = current_point["position"][0]
        self.point.pose.position.y = current_point["position"][1]

        self.point.pose.orientation.x = current_point["orientation"][0]
        self.point.pose.orientation.y = current_point["orientation"][1]
        self.point.pose.orientation.z = current_point["orientation"][2]
        self.point.pose.orientation.w = current_point["orientation"][3]

        self.waypointPublisher.publish(self.point)
        #self.get_logger().info('Publication du waypoint')



    def verify_waypoint_callback(self, amcl_msg: PoseWithCovarianceStamped):
        #self.get_logger().info('Verification')

        if self.waypoint_count < len(self.waypoint_list):
            #self.get_logger().info('Verification')
        
            target_x_pose = self.current_point["position"][0]
            target_y_pose = self.current_point["position"][1]


            amcl_x_pose = amcl_msg.pose.pose.position.x
            amcl_y_pose = amcl_msg.pose.pose.position.y

            """
            amcl_x_orient = amcl_msg.pose.pose.orientation.x
            amcl_y_orient = amcl_msg.pose.pose.orientation.y
            amcl_z_orient = amcl_msg.pose.pose.orientation.z
            amcl_w_orient = amcl_msg.pose.pose.orientation.w 
            """

            #self.get_logger().warn("msg err")

            distance_position = math.sqrt((target_x_pose  - amcl_x_pose)**2 + (target_y_pose  - amcl_y_pose)**2)

            if distance_position < 0.1:
                
                self.get_logger().info(f"Waypointl atteint ! Distance: {distance_position}")
                
                #si on arrive au point de decharge :
                #on ouvre le collecteur puis on recule pendant 1 seconde puis vas au point suivant
                if self.waypoint_count % 2 == 1:
                    
                    self.get_logger().info('point de decharge')
                    self.WasteCollector_angle.data = 90
                    for i in range(3): self.pub_WasteCollector.publish(self.WasteCollector_angle)
                    
                    #time.sleep(2.0)
                    
                    twist = Twist()
                    twist.linear.x = -1.0
                    twist.linear.y = 0.0
                    twist.angular.z = 0.0
                    for i in range(3): self.pub_cmdVel.publish(twist)
                    
                    """
                    time.sleep(2.0)
                    
                    twist.linear.x = 0.0
                    twist.linear.y = 0.0
                    twist.angular.z = 0.0
                    for i in range(3): self.pub_cmdVel.publish(twist)
                    """
                

                #si on arrive à un quartier :
                #on avance dans le quartier en ligne droite pendant 1 seconde 
                #puis on s'arrete et on ferme le collecteur et on va vers le point de décharge
                if self.waypoint_count % 2 == 0:
                    self.get_logger().info(f'Quartier : {self.waypoint_count+1}')
                    twist = Twist()
                    twist.linear.x = 1.0
                    twist.linear.y = 0.0
                    twist.angular.z = 0.0
                    for i in range(3): self.pub_cmdVel.publish(twist)
                    
                    """
                    time.sleep(1.0)
                    
                    twist.linear.x = 0.0
                    twist.linear.y = 0.0
                    twist.angular.z = 0.0
                    for i in range(3): self.pub_cmdVel.publish(twist)
                    """

                    time.sleep(1.0)
                    
                    self.WasteCollector_angle.data = 150
                    for i in range(3): self.pub_WasteCollector.publish(self.WasteCollector_angle)

                    #time.sleep(1.0)
                

                self.waypoint_count += 1
                self.current_point = self.waypoint_list[self.waypoint_count]
                self.waypoint_actif = True
            else:
                #self.waypoint_count = self.waypoint_count
                self.waypoint_actif = False
        else:
            self.get_logger().info("Tous les waypoints ont été atteints. ")
            return




def main(args=None):
    rclpy.init(args=args)
    node = WaypointPub()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()



if __name__ == '__main__':
    main()
