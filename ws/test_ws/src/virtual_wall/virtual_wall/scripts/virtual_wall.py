#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
import numpy as np
from copy import deepcopy
from visualization_msgs.msg import Marker
from geometry_msgs.msg import Point

class VirtualLaserPoint(Node):
    def __init__(self):
        super().__init__("VirtualLaserPoint")
        self.separation_wall_point = []
        self.declare_parameter('pas', 0.007) 
        self.declare_parameter('coordonne_ymax', 2.5) #coordonnées x ou y ici y = 2.5
        self.declare_parameter('coordonne_ymin', -2.5) #coordonnées x ou y ici y = -2.5
        self.declare_parameter('coordonne_xmax', 0) #coordonnées x ou y ici x = 0
        self.declare_parameter('coordonne_xmin', 0)

        self.pas = self.get_parameter("pas").value
        self.coordonne_ymax = self.get_parameter("coordonne_ymax").value
        self.coordonne_ymin = self.get_parameter("coordonne_ymin").value
        self.coordonne_xmax = self.get_parameter("coordonne_xmax").value
        self.coordonne_xmin = self.get_parameter("coordonne_xmin").value

        self.point_pub = self.create_publisher(Marker, 'visualization_marker', 10)
        self.timer = self.create_timer(1.0, self.publish_line)

        #self.virtual_point_pub = self.create_publisher(LaserScan, "/hack_scan", 10 )

        #self.scan_subscriber = self.create_subscription(LaserScan, "/scan", self.scan_callback, 10)


        y_point = self.nbre_total_point(self.pas, self.coordonne_ymax, self.coordonne_ymin)
        x_point = self.nbre_total_point(self.pas, self.coordonne_xmax, self.coordonne_xmin)
        #print(y_point)
        #print(x_point)

        if len(x_point)== len(y_point):
            self.separation_wall_point = list(zip(x_point,y_point))
        elif len(x_point) == 1:
            for y in y_point:
                self.separation_wall_point.append((x_point[0], y))
        elif len(y_point) == 1:
            for x in x_point:
                self.separation_wall_point.append((x, y_point[0]))
        
        self.get_logger().info('Pret !!!')
        #print(self.separation_wall_point)



    def nbre_total_point(self, pas, v_max, v_min):
        nbre_point = int(((v_max - (v_min))/pas) + 1) #calcul du nombre total de point virtuel
        return np.linspace(v_min, v_max, nbre_point)


    def publish_line(self):
        marker = Marker()
        marker.header.frame_id = "odom"   # repere de reference
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.ns = "line"
        marker.id = 0
        marker.type = Marker.LINE_STRIP   # <--- Ligne continue
        marker.action = Marker.ADD

        marker.pose.orientation.w = 1.0
        #epaisseur de la ligne
        marker.scale.x = 0.05 # uniquement X est utilise pour LINE_STRIP
        # Couleur (rouge)
        marker.color.r = 1.0
        marker.color.g = 0.0
        marker.color.b = 0.0
        marker.color.a = 1.0

        # Ajouter les points à la ligne
        for (x, y) in self.separation_wall_point:
            p = Point()
            p.x = x
            p.y = y
            p.z = 0.0
            marker.points.append(p)

        self.point_pub.publish(marker)

def main(args=None):
    rclpy.init(args=args)
    node = VirtualLaserPoint()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    rclpy.shutdown()

if __name__=="__main__":
    main()