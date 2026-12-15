from setuptools import find_packages, setup

package_name = 'jetbot_motors'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch',
            ['launch/motors.launch.py']),
        ('share/' + package_name + '/config',
            ['config/motor_params.yaml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='ran',
    maintainer_email='ran@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'motors = jetbot_motors.motors_node:main',
        ],
    },
)
