#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np
import time

try:
    from ultralytics import YOLO
    HAS_YOLO = True
except ImportError:
    HAS_YOLO = False

class InferenceNode(Node):
    """
    ROS2 Node for running Real-time inference on separated RGB/Thermal images.
    Subscribes to RGB or Thermal image topic, runs YOLOv8 Segmentation, 
    and publishes the output mask or annotated image.
    """
    def __init__(self):
        super().__init__('inference_node')
        self.bridge = CvBridge()
        
        # Declare parameters
        self.declare_parameter('input_topic', '/rgbt/rgb/image_raw')
        self.declare_parameter('output_topic', '/rgbt/rgb/inference_result')
        self.declare_parameter('weights_path', 'yolov8n-seg.pt')
        self.declare_parameter('confidence_threshold', 0.5)

        input_topic = self.get_parameter('input_topic').get_parameter_value().string_value
        output_topic = self.get_parameter('output_topic').get_parameter_value().string_value
        weights_path = self.get_parameter('weights_path').get_parameter_value().string_value
        self.conf_th = self.get_parameter('confidence_threshold').get_parameter_value().double_value

        # Load Model
        if HAS_YOLO:
            self.get_logger().info(f'Loading model weights from {weights_path}...')
            self.model = YOLO(weights_path)
            self.get_logger().info('Model loaded successfully.')
        else:
            self.get_logger().warning('Ultralytics package not found. Inference will not be performed.')
            self.model = None

        # Subscription and Publisher
        self.subscription = self.create_subscription(
            Image,
            input_topic,
            self.listener_callback,
            10)
        self.publisher_ = self.create_publisher(Image, output_topic, 10)

        self.get_logger().info(f'Inference Node started. Subscribed to {input_topic}')

    def listener_callback(self, msg):
        start_time = time.time()
        try:
            # Convert ROS Image message to OpenCV image
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

            # Run inference if model is available
            if self.model is not None:
                results = self.model(cv_image, conf=self.conf_th, verbose=False)
                # Plot the results on the image
                annotated_frame = results[0].plot()
            else:
                annotated_frame = cv_image # fallback if no model

            # Convert OpenCV image back to ROS message
            out_msg = self.bridge.cv2_to_imgmsg(annotated_frame, encoding='bgr8')
            out_msg.header = msg.header
            self.publisher_.publish(out_msg)

            # Log inference speed
            process_time_ms = (time.time() - start_time) * 1000
            self.get_logger().debug(f'Inference executed in {process_time_ms:.2f} ms')
            
        except Exception as e:
            self.get_logger().error(f'Error during inference: {str(e)}')

def main(args=None):
    rclpy.init(args=args)
    node = InferenceNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
