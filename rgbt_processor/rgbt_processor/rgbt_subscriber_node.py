#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CompressedImage
from cv_bridge import CvBridge
import cv2
import numpy as np

class RGBTProcessorNode(Node):
    def __init__(self):
        super().__init__('rgbt_processor_node')
        self.bridge = CvBridge()

        # Subscribe to compressed RGBT image topic
        self.subscription = self.create_subscription(
            CompressedImage,
            '/camera/rgbt/image_raw/compressed',
            self.listener_callback,
            10)
        
        # Publishers for split RGB and Thermal channels
        self.rgb_publisher = self.create_publisher(Image, '/camera/rgb/image_raw', 10)
        self.thermal_publisher = self.create_publisher(Image, '/camera/thermal/image_raw', 10)

        self.get_logger().info('RGBT Processor Node has been started')

    def listener_callback(self, msg):
        """
        Callback to handle RGBT compressed images.
        1. Decompress
        2. Split RGBT (assuming RGB + Thermal stacked or channel-wise)
        3. Enhance Thermal
        4. Publish
        """
        try:
            # Decode compressed image
            np_arr = np.frombuffer(msg.data, np.uint8)
            rgbt_image = cv2.imdecode(np_arr, cv2.IMREAD_UNCHANGED)

            if rgbt_image is None:
                self.get_logger().error('Failed to decode image')
                return

            # Example: RGBT split logic (Modify based on actual data format)
            # Assuming RGB is 3 channels and Thermal is 1 channel
            # We'll split the RGBT image into RGB and Thermal
            h, w, c = rgbt_image.shape
            if c == 4:
                rgb_img = rgbt_image[:, :, :3]
                thermal_img = rgbt_image[:, :, 3]
            else:
                self.get_logger().warn(f'Unexpected image shape: {rgbt_image.shape}')
                return

            # Enhance Thermal Image (e.g., Histogram Equalization)
            enhanced_thermal = cv2.equalizeHist(thermal_img)

            # Convert to ROS messages
            rgb_msg = self.bridge.cv2_to_imgmsg(rgb_img, encoding='bgr8')
            thermal_msg = self.bridge.cv2_to_imgmsg(enhanced_thermal, encoding='mono8')

            # Headers (sync)
            rgb_msg.header = msg.header
            thermal_msg.header = msg.header

            # Publish
            self.rgb_publisher.publish(rgb_msg)
            self.thermal_publisher.publish(thermal_msg)

        except Exception as e:
            self.get_logger().error(f'Error processing RGBT image: {str(e)}')

def main(args=None):
    rclpy.init(args=args)
    node = RGBTProcessorNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
