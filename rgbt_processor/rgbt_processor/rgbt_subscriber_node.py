#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CompressedImage
from cv_bridge import CvBridge
import cv2
import numpy as np

class RGBTProcessorNode(Node):
    """
    RGBT Processor Node for Robot cooking scenario.
    Subscribes to a compressed RGBT image stream, decompresses it,
    splits it into RGB and Thermal channels, applies enhancing techniques to Thermal,
    and republishes them individually. Also monitors and logs the processing speed.
    """
    def __init__(self):
        super().__init__('rgbt_processor_node')
        self.bridge = CvBridge()

        # Declare ROS Parameters
        self.declare_parameter('input_topic', '/rgbt/rgbt/compressed')
        self.declare_parameter('rgb_topic', '/rgbt/rgb/image_raw')
        self.declare_parameter('thermal_topic', '/rgbt/thermal/image_raw')

        input_topic = self.get_parameter('input_topic').get_parameter_value().string_value
        rgb_topic = self.get_parameter('rgb_topic').get_parameter_value().string_value
        thermal_topic = self.get_parameter('thermal_topic').get_parameter_value().string_value

        # Subscribe to compressed RGBT image topic according to ROS bag metadata
        self.subscription = self.create_subscription(
            CompressedImage,
            input_topic,
            self.listener_callback,
            10)
        
        # Publishers for split RGB and Thermal channels
        self.rgb_publisher = self.create_publisher(Image, rgb_topic, 10)
        self.thermal_publisher = self.create_publisher(Image, thermal_topic, 10)

        self.get_logger().info('RGBT Processor Node has been started.')

    def listener_callback(self, msg):
        """
        Callback to handle RGBT compressed images.
        
        Args:
            msg (CompressedImage): The incoming compressed RGBT image message.

        Steps:
            1. Decompress
            2. Split RGBT (assuming RGB + Thermal stacked)
            3. Enhance Thermal (Normalization & Colormap)
            4. Publish & Calculate Speed
        """
        import time
        start_time = time.time()

        try:
            # Decode compressed image
            np_arr = np.frombuffer(msg.data, np.uint8)
            rgbt_image = cv2.imdecode(np_arr, cv2.IMREAD_UNCHANGED)

            if rgbt_image is None:
                self.get_logger().error('Failed to decode image')
                return

            # Extract RGBT following the decompression logic (RGBA2BGRA format expected from compression script)
            h, w, c = rgbt_image.shape
            if c == 4:
                # Based on the prompt's compression logic: `cvtColor(rgbt_compressed, cv2.COLOR_RGBA2BGRA)`
                # The assumption is [B, G, R, Thermal(alpha)] if looking at BGRA struct, 
                # or we just split the first 3 channels and use 4th for thermal.
                bgr_img = rgbt_image[:, :, :3]
                thermal_img = rgbt_image[:, :, 3]
            else:
                self.get_logger().warn(f'Unexpected image shape: {rgbt_image.shape}')
                return

            # Enhance Thermal Image: Normalize and apply Colormap for better readability
            # Normalize thermal to 0-255 using min-max
            normalized_thermal = cv2.normalize(thermal_img, None, 0, 255, cv2.NORM_MINMAX)
            enhanced_thermal = cv2.applyColorMap(normalized_thermal.astype(np.uint8), cv2.COLORMAP_INFERNO)

            # Convert to ROS messages
            rgb_msg = self.bridge.cv2_to_imgmsg(bgr_img, encoding='bgr8')
            thermal_msg = self.bridge.cv2_to_imgmsg(enhanced_thermal, encoding='bgr8')

            # Headers (sync)
            rgb_msg.header = msg.header
            thermal_msg.header = msg.header

            # Publish
            self.rgb_publisher.publish(rgb_msg)
            self.thermal_publisher.publish(thermal_msg)

            # Calculate and log speed
            process_time_ms = (time.time() - start_time) * 1000
            self.get_logger().debug(f'Image processed in {process_time_ms:.2f} ms')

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
