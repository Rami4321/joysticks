#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from carmy_msgs.msg import ArmTarget
from carmy_msgs.msg import MotorMotionControl
from carmy_msgs.msg import MotorFeedback
import math

# Constants
# How much to scale the arm target angles into motor commands. This is a placeholder value and should be tuned based on the actual arm mechanics.
GAIN = math.pi * 2.5 * 1.5

STAGE_1_X_MOTOR_ID = 1
STAGE_1_Y_MOTOR_ID = 2
STAGE_2_X_MOTOR_ID = 3
STAGE_2_Y_MOTOR_ID = 4

ID_TO_MOTOR_NAME = {
    STAGE_1_X_MOTOR_ID: "stage_1_x",
    STAGE_1_Y_MOTOR_ID: "stage_1_y",
    STAGE_2_X_MOTOR_ID: "stage_2_x",
    STAGE_2_Y_MOTOR_ID: "stage_2_y"}

DEBUG_LOGGING = False 

class ArmControllerNode(Node):
    def __init__(self):
        super().__init__('arm_controller_node')

        #subscribe to the arm target topic
        self.sub = self.create_subscription(ArmTarget, "/arm_target", self.handle_arm_target, 10)
        
        #subscript to the motor feedback topic to get the current motor positions 
        self.motor_feedback_sub = self.create_subscription(MotorFeedback, '/motor_feedback', self.handle_motor_feedback, 10)

        #publish motor commands to the custom motor message topic
        self.motor_pub = self.create_publisher(MotorMotionControl, '/motion_control', 10)
        self.timer = self.create_timer(0.0125, self.publish_motor_commands)

        self.joystick_target = None  # Store the latest ArmTarget message
        self.pose = {name: [0, 0.0, 0.0, 0.0, 0.0] for name in ID_TO_MOTOR_NAME.values()}  # Store the latest motor feedback
        
        self.next_motor = 1  # Initialize the next motor to be controlled

        # Read current motor positions and set homing offsets. These values should be determined through calibration.
        self.homing_offsets = {name: None for name in ID_TO_MOTOR_NAME.values()}

    # Callback for receiving arm target messages
    def handle_arm_target(self, msg: ArmTarget):
        # Log the received arm target for debugging
        if not DEBUG_LOGGING:
            self.get_logger().info(f"Received ArmTarget: stage_1_x_angle={msg.stage_1_x_angle}, stage_1_y_angle={msg.stage_1_y_angle}, stage_2_x_angle={msg.stage_2_x_angle}, stage_2_y_angle={msg.stage_2_y_angle}, gripper={msg.gripper}, mode={msg.mode}, enabled={msg.enabled}")
        
        self.joystick_target = msg
    
    # Callback for receiving motor feedback messages
    def handle_motor_feedback(self, msg: MotorFeedback):
        # Log the received motor feedback for debugging
        if DEBUG_LOGGING:
            self.get_logger().info(f"Received MotorFeedback: motor_id={msg.motor_id}, motor_connected={msg.connected}, position={msg.position}, velocity={msg.velocity}, torque={msg.torque}, temperature={msg.temperature}")
        motor_name = ID_TO_MOTOR_NAME.get(msg.motor_id)
        if motor_name is None:
            self.get_logger().warning(f"Unknown motor_id={msg.motor_id} in feedback. Ignoring.")
            return

        self.pose[motor_name] = [msg.connected, msg.position, msg.velocity, msg.torque, msg.temperature]

        # Latch homing offset once per motor from the first feedback sample.
        if self.homing_offsets[motor_name] == None:
            self.homing_offsets[motor_name] = msg.position
            self.get_logger().info(f"Set homing offset for {motor_name} to {msg.position}.")
            
    # Convert target pose/angles into MotorMotionControl messages
    def publish_motor_commands(self):
        target = self.joystick_target
        if target is None:
            if DEBUG_LOGGING:
                self.get_logger().info("No ArmTarget received yet. Skipping motor command publication.")
            return  # No target to process
        if not target.enabled:
            if DEBUG_LOGGING:
                self.get_logger().info("ArmTarget is not enabled. Skipping motor command publication.")
            return  # Arm target is not enabled
        
        # Position, velocity, kp, kd, and torque 
        velocity = 0.0
        kp = 10.0
        kd = 1.0
        torque = 0.0
        
        for (motor_name, offset) in self.homing_offsets.items():
            if offset is None and self.pose[motor_name][0] != 0:
                self.get_logger().info(f"Homing offset for {motor_name} not set yet. Skipping motor command publication.")
                return  # Homing offsets not set yet
        
        #TODO : Implement a more sophisticated control strategy.
        # Maleen can whip the joystick around and break the arm.
        match self.next_motor:
            case 0:
                # if self.pose["stage_2_y"][0] != 0:   
                self.motor_pub.publish(self.build_motor_command(STAGE_2_Y_MOTOR_ID, (target.stage_2_y_angle * GAIN) + self.homing_offsets["stage_2_y"], velocity, kp, kd, torque))
            case 1:
                # if self.pose["stage_2_x"][0] != 0:
                self.motor_pub.publish(self.build_motor_command(STAGE_2_X_MOTOR_ID, (target.stage_2_x_angle * GAIN) + self.homing_offsets["stage_2_x"], velocity, kp, kd, torque))
            case 2:
                # if self.pose["stage_1_y"][0] != 0:
                self.motor_pub.publish(self.build_motor_command(STAGE_1_Y_MOTOR_ID, (target.stage_1_y_angle * GAIN) + self.homing_offsets["stage_1_y"], velocity, kp, kd, torque))
            case 3:
                # if self.pose["stage_1_x"][0] != 0:
                self.motor_pub.publish(self.build_motor_command(STAGE_1_X_MOTOR_ID, (target.stage_1_x_angle * GAIN) + self.homing_offsets["stage_1_x"], velocity, kp, kd, torque))
            
        self.next_motor = (self.next_motor + 1) % 4  # Cycle through motor IDs 1-4
        
        self.get_logger().info(f"Published MotorMotionControl commands for motor {self.next_motor}.")
        return 
    
    # Helper function to build a MotorMotionControl message for a given motor ID and parameters
    def build_motor_command(self, motor_id: int, position: float, velocity: float, kp: float, kd: float, torque: float) -> MotorMotionControl:
        if motor_id < 1 or motor_id > 4:
            self.get_logger().error(f"Invalid motor_id: {motor_id}. Must be between 1 and 4.")
            return None
        # Add other guard clauses here as needed for position, velocity, kp, kd, torque ranges.
        return MotorMotionControl(motor_id=motor_id, position=position, velocity=velocity, kp=kp, kd=kd, torque=torque)


def main(args=None):
    rclpy.init(args=args)
    node = ArmControllerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
