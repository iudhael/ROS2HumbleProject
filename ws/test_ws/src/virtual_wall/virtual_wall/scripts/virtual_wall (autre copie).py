#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
import numpy as np
from copy import deepcopy


class VirtualLaserPoint(Node):
    def __init__(self):
        super().__init__("VirtualLaserPoint")
        self.separation_wall_point = []
        self.declare_parameter('pas', 0.02) 
        self.declare_parameter('coordonne_ymax', 2.5) #coordonnées x ou y ici y = 2.5
        self.declare_parameter('coordonne_ymin', -2.5) #coordonnées x ou y ici y = -2.5
        self.declare_parameter('coordonne_xmax', 0) #coordonnées x ou y ici x = 0
        self.declare_parameter('coordonne_xmin', 0)

        self.pas = self.get_parameter("pas").value
        self.coordonne_ymax = self.get_parameter("coordonne_ymax").value
        self.coordonne_ymin = self.get_parameter("coordonne_ymin").value
        self.coordonne_xmax = self.get_parameter("coordonne_xmax").value
        self.coordonne_xmin = self.get_parameter("coordonne_xmin").value


        self.virtual_point_pub = self.create_publisher(LaserScan, "/hack_scan", 10 )

        self.scan_subscriber = self.create_subscription(LaserScan, "/scan", self.scan_callback, 10)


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


    def scan_callback(self, scan_msg):
        #new_scan = deepcopy(scan_msg)
        new_scan = LaserScan()
        new_scan.header = scan_msg.header
        new_scan.angle_min = scan_msg.angle_min
        new_scan.angle_max = scan_msg.angle_max
        new_scan.angle_increment = scan_msg.angle_increment
        new_scan.time_increment = scan_msg.time_increment
        new_scan.scan_time = scan_msg.scan_time
        new_scan.range_min = scan_msg.range_min
        new_scan.range_max = scan_msg.range_max


        nbre_point = int((new_scan.angle_max - new_scan.angle_min)/new_scan.angle_increment) + 1
        custum_ranges = [float(3)] * nbre_point
        


        #parametres pour la conversion polaire 
        # scan_msg.range_max
        # scan_msg.angle_min
        # scan_msg.angle_increment

        #parcour de chaque point virtuel
        for x, y in self.separation_wall_point:
            #conversion en coordonnées polaire
            d = np.sqrt(x**2 + y**2) #distance (portée)
            theta = np.arctan2(y, x) #Angle
            print(theta)

            # 1. Vérifier la portée et le champ de vision
            if d < new_scan.range_max and new_scan.angle_min <= theta <= new_scan.angle_max:
                # 2. Calculer l'index correspondant dans le tableau des ranges
                index = int((theta - new_scan.angle_min)/ new_scan.angle_increment)
                # 3. S'assurer que l'index est dans les limites du tableau
                if 0 <= index < nbre_point:
                    # 4. Appliquer la logique de fusion (prendre la portée la plus courte)
                    # Si la portée simulée est plus courte que celle lue par le capteur (ou 'inf'), on la remplace.
                    custum_ranges[index] = min(custum_ranges[index], d)

        new_scan.ranges = custum_ranges
        self.virtual_point_pub.publish(new_scan)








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