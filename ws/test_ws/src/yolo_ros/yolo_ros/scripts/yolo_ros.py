#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge, CvBridgeError
from ultralytics import YOLO
import cv2


class YoloObjDetection(Node):
    def __init__(self):
        super().__init__("YoloObjDetection")
        self.bridge = CvBridge()
        # Load a pre-trained YOLO model
        self.model = YOLO("yolo11n.pt")
        #offre la possibilite de passer le topic de la camera comme parametre lors de l'appelle du noeud
        self.declare_parameter('camera_topic', '/camera/image_raw')
        


        self.camera_topic = self.get_parameter('camera_topic').value 
        self.objDetectSub = self.create_subscription(Image, self.camera_topic, self.camera_callback, 10)

        self.objDetectDataPub = self.create_publisher(String, "obj_detect_info", 10)
        self.objDetectImagePub = self.create_publisher(Image, "obj_detect_image", 10)
        self.get_logger().info("Noeud YoloObjDetection pret")

    #fonction de publication des infos qr code decoder et de l'image modifier
    def commandPublisher(self, img, texte):
        
        msg = String()
        
        try:
            msg.data = str(texte)
        except Exception as e:
            self.get_logger().info(f"un probleme est survenu {e}")
        
        image = Image()
        image = img

        self.objDetectDataPub.publish(msg)
        self.objDetectImagePub.publish(image)


    
    #tracer d'un rectangle autourt des qr code
    def get_obj_data(self, frame_in):
        #si aucun qr code n'est detecté


        for resultat in frame_in:
            boxes = resultat.boxes
            classe_names = resultat.names
            #print(classe_names)
            for boxe in boxes:
                class_id = int(boxe.cls[0]) # 

                # Utilisation de l'id pour trouver le nom de la classe
                object_name = classe_names[class_id]
                
                #print(type(object_name))
                
                return object_name


    def camera_callback(self, imageRaw):
        #self.get_logger().info(f"image : {imageRaw}")
        try:
            image = self.bridge.imgmsg_to_cv2(imageRaw, desired_encoding="rgb8")

            #self.get_logger().info(f"image convertie ")
        except CvBridgeError as e:
            self.get_logger().info(f"pb de conversion ")

        # Start tracking objects in a video
        # You can also use live video streams or webcam input
        new_img = self.model(source=image, save=False, show=False, verbose=False)
        texte = self.get_obj_data(new_img)

        new_img = cv2.cvtColor(new_img[0].plot(), cv2.COLOR_BGR2RGB)
        new_img = self.bridge.cv2_to_imgmsg(new_img , encoding= "rgb8")

        self.commandPublisher(new_img, texte) # publication 








def main(args=None):
    rclpy.init(args=args)

    node = YoloObjDetection()

    
    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    node.destroy_node()

    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
