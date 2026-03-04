import rclpy # pyright: ignore[reportMissingImports]
from rclpy.node import Node # pyright: ignore[reportMissingImports]
from std_msgs.msg import String
from sensor_msgs.msg import Joy
from geometry_msgs.msg import Point
import serial
from rclpy.duration import Duration

class SerialPublisherSubscriber(Node):
    def __init__(self):
        super().__init__('serial_comm_node')
        self.publisher_ = self.create_publisher(String, 'serial_data_out', 10)
        self.subscription1 = self.create_subscription(
            Joy,
            '/joy',
            self.joystick_callback,
            10)
        self.subscription2 = self.create_subscription(
            Point,
            '/OccCommand',
            self.command_callback,
            10)
        self.serial_port = serial.Serial('/dev/ttyCH341USB0', 115200, timeout=1) # Adjust port and baud rate
        self.serial_port.setDTR(True)
        self.get_clock().sleep_for(Duration(seconds=0.1))
        self.serial_port.setDTR(False)
        self.get_clock().sleep_for(Duration(seconds=1))
        self.timer = self.create_timer(0.1, self.read_serial_data)
        self.controllerTimer = self.create_timer(0.025, self.send_control_data)
        self.forwardPos = 0  # Initial position
        self.turningPos = 0  # Initial position

    def command_callback(self, msg):
        # self.get_logger().info(f"Received Point message: x={msg.x}, y={msg.y}, z={msg.z}")
        if(msg.x == 0):
            self.serial_port.write("STOP\n".encode('ascii')) # Send data to serial
            self.get_logger().info('Sent "stop" to serial port')
        elif(msg.x == 1):
            self.serial_port.write("START\n".encode('ascii')) # Send data to serial
            self.get_logger().info('Sent "start" to serial port')
        elif(msg.x == 2):
            self.serial_port.write("CALB\n".encode('ascii')) # Send data to serial
            self.get_logger().info('Sent "calibrate" to serial port')
        elif(msg.x == 3):         
            self.forwardPos = msg.y  # Update forward position based on joystick input
            self.get_logger().info('Sent "forward position update" to serial port')
        elif(msg.x == 4):
            self.turningPos = msg.y  # Update turning position based on joystick input
            self.get_logger().info('Sent "turning position update" to serial port')


    def joystick_callback(self, msg):
        if(msg.buttons[0] == 1):
            self.serial_port.write("STOP\n".encode('ascii')) # Send data to serial
            self.get_logger().info('Sent "stop" to serial port')
        if(msg.buttons[3] == 1):
            self.serial_port.write("CALB\n".encode('ascii')) # Send data to serial
            self.get_logger().info('Sent "calibrate" to serial port')
        if(msg.buttons[1] == 1):
            self.serial_port.write("START\n".encode('ascii')) # Send data to serial
            self.get_logger().info('Sent "start" to serial port')
        if(msg.axes[7] == 0 and getattr(self, 'pullyState', None) != "STOP"): 
            self.pullyState = "STOP"
            self.serial_port.write("PULLYSTOP\n".encode('ascii')) # Send data to serial
            self.get_logger().info('Sent "pulley stop" to serial port')
        if(msg.axes[7] == 1 and getattr(self, 'pullyState', None) != "UP"): 
            self.pullyState = "UP"
            self.serial_port.write("PULLYUP\n".encode('ascii')) # Send data to serial
            self.get_logger().info('Sent "pulley up" to serial port')
        elif(msg.axes[7] == -1 and getattr(self, 'pullyState', None) != "DOWN"): 
            self.pullyState = "DOWN"
            self.serial_port.write("PULLYDOWN\n".encode('ascii')) # Send data to serial
            self.get_logger().info('Sent "pulley down" to serial port')
        if(msg.buttons[5] == 1):
            self.serial_port.write("GRAB\n".encode('ascii')) # Send data to serial
            self.get_logger().info('Sent "grab" to serial port')
        if(msg.buttons[4] == 1):
            self.serial_port.write("RELEASE\n".encode('ascii')) # Send data to serial
            self.get_logger().info('Sent "release" to serial port')

        self.forwardPos = msg.axes[1]  # Update forward position based on joystick input
        self.turningPos = msg.axes[3]  # Update turning position based on joystick input

    def send_control_data(self):       
        turning_value = int(self.turningPos * 45)
        forward_value = int(self.forwardPos * 100)
        try:
            self.serial_port.write("TURN\n".encode('ascii'))
            self.serial_port.write(str(turning_value).encode('ascii'))
            # self.serial_port.write("\n".encode('ascii'))
            self.serial_port.write("FORW\n".encode('ascii'))
            self.serial_port.write(str(forward_value).encode('ascii'))
            # self.serial_port.write("\n".encode('ascii'))
        except Exception as e:
            self.get_logger().error(f'Error sending turning value: {e}')    
        
    def read_serial_data(self):
        if self.serial_port.in_waiting > 0:
            try:
                data = self.serial_port.readline().decode('ascii').strip()
                msg = String()
                msg.data = data
                self.publisher_.publish(msg)
                # self.get_logger().info(f'Read serial data: "{msg.data}"')
            except Exception as e:
                self.get_logger().error(f'Error reading serial data: {e}')
        # need to add arduino not responding check

def main(args=None):
    rclpy.init(args=args)
    node = SerialPublisherSubscriber()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()