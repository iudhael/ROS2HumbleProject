#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from pyzbar.pyzbar import decode, ZBarSymbol
import cv2
from sensor_msgs.msg import Image
#from interfaces.msg import QrCodeData
from std_msgs.msg import String
import numpy as np
from cv_bridge import CvBridge, CvBridgeError

class QRCodeDecoder(Node):
    def __init__(self):
        super().__init__("QRCodeDecoder")
        self.declare_parameter('camera_topic', '/camera/color/image_raw')
        self.bridge = CvBridge()
        self.qr_data = []

        self.camera_topic = self.get_parameter('camera_topic').value
        self.qrSubscriber = self.create_subscription(Image, self.camera_topic, self.camera_callback, 10)

        self.qrCodeDataPublisher = self.create_publisher(String, "qr_code_info", 10)
        self.qrCodeImagePublisher = self.create_publisher(Image, "qr_code_image", 10)

        self.get_logger().info("QRCodeDecoder ready !!!")


    #fonction de publication des infos qr code decoder et de l'image modifier
    def commandPublisher(self, img, texte):
        #msg = QrCodeData()
        msg = String()
        msg.data = texte
        image = Image()
        image = img

        self.qrCodeDataPublisher.publish(msg)
        self.qrCodeImagePublisher.publish(image)



    #identification des qr code et decodage
    def get_qr_code_data(self, frame_input):
        try:
            gray_image = cv2.cvtColor(frame_input, cv2.COLOR_BGR2GRAY)
            return decode(gray_image)
            #return  decode(gray_image, symbols=[ZBarSymbol.QRCODE])
        except Exception as e:
            
            self.get_logger().info(f"erreur de decodage {e}")
            return []
    
    #tracer d'un rectangle autourt des qr code
    def draw_polygone(self, frame_in, qrobj):
        #si aucun qr code n'est detecté
        
        if not qrobj: 
            #self.get_logger().info(f"draw polygone: pas de qr code {qrobj}")
            return frame_in, ""
        else:
            for obj in qrobj:
                #print("draw polygone:  code detecter")
                try:
                    text = obj.data.decode('utf-8') # recuperer l'information du qr code 
                except Exception:
                    continue

                #self.qr_data.append(text) #ajouter la donner decoder du qr code a la liste

                pts = obj.polygon #fourni une liste de coordonnees des 4 coins du qr code detecter
                if pts is None or len(pts) != 4:
                    self.get_logger().warn( f"Invalid QR polygon ({0 if pts is None else len(pts)} points), skipping")
                    continue
                pts = np.array([pts], np.int32) #transforme pts en un tableau numpy array 
                #print(f"avant le reshap {pts.shape}")

                pts = pts.reshape((4,1,2))

                #print(f"apres le reshap {pts.shape}")

                cv2.polylines(frame_in, [pts], True, (0,255,0), 2)
                cv2.putText(frame_in, text, (obj.rect.left - 20, obj.rect.top - 10), cv2.FONT_HERSHEY_PLAIN, 1.5, (0,255,0), 2)

                return frame_in, text
                
        return frame_in, ""


    def camera_callback(self, imageRaw):
        #self.get_logger().info(f"image : {imageRaw}")

        try:
            image = self.bridge.imgmsg_to_cv2(imageRaw, desired_encoding="bgr8")

            #self.get_logger().info(f"image convertie ")
        except CvBridgeError as e:
            self.get_logger().info(f"pb de conversion ")

        qr_obj = self.get_qr_code_data(image)

        frame, texte = self.draw_polygone(image, qr_obj)
        # ajouter de facon unique les données de qr_code dans la liste
        if texte:
            if texte not in self.qr_data:
                self.qr_data.append(texte)
                print(self.qr_data)
            else:
                pass



        new_img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        new_img = self.bridge.cv2_to_imgmsg(new_img, encoding= "rgb8")

        self.commandPublisher(new_img, texte) # publication 

        #cv2.imshow("qr code decode", frame)
        #cv2.waitKey(1)


def main(args=None):
    rclpy.init(args=args)

    node = QRCodeDecoder()

    
    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    node.destroy_node()

    rclpy.shutdown()


if __name__ == '__main__':
    main()
