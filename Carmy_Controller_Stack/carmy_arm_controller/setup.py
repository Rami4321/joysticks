from setuptools import find_packages, setup

package_name = 'carmy_arm_controller'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='root',
    maintainer_email='u3284439@uni.canberra.edu.au',
    description='Arm control layer for translating arm targets into motor commands',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'arm_controller_node = carmy_arm_controller.arm_controller_node:main',
        ],
    },
)
