from setuptools import setup
import os
from glob import glob

package_name = 'rgbt_processor'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='User',
    maintainer_email='user@example.com',
    description='ROS2 Package for spliting RGBT images and segmentation.',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'rgbt_subscriber_node = rgbt_processor.rgbt_subscriber_node:main',
            'inference_node = rgbt_processor.inference_node:main'
        ],
    },
)
