import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from sensor_msgs.msg import Joy
import serial
from rclpy.duration import Duration

class SerialPublisherSubscriber(Node):
    def __init__(self):
        super().__init__('serial_comm_node')
        self.publisher_ = self.create_publisher(String, 'serial_data_out', 10)
        self.subscription = self.create_subscription(
            Joy,
            '/joy',
            self.joystick_callback,
            10)
        self.serial_port = serial.Serial('/dev/ttyCH341USB0', 19200, timeout=1) # Adjust port and baud rate
        self.serial_port.setDTR(True)
        self.get_clock().sleep_for(Duration(seconds=0.1))
        self.serial_port.setDTR(False)
        self.get_clock().sleep_for(Duration(seconds=1))
        self.timer = self.create_timer(0.1, self.read_serial_data)
        self.controllerTimer = self.create_timer(0.1, self.send_control_data)
        self.forwardPos = 0  # Initial position
        self.turningPos = 0  # Initial position

    def joystick_callback(self, msg):
        if(msg.buttons[0] == 1):
            self.serial_port.write("STOP\n".encode('ascii')) # Send data to serial
            self.get_logger().info('Sent "stop" to serial port')
        if(msg.buttons[3] == 1):
            self.serial_port.write("CALB\n".encode('ascii')) # Send data to serial
            self.get_logger().info('Sent "calibrate" to serial port')
        if(msg.buttons[1] == 1):
            self.serial_port.write("START\n".encode('ascii')) # Send data to serial
            
        self.forwardPos = msg.axes[1]  # Update forward position based on joystick input
        self.turningPos = msg.axes[3]  # Update turning position based on joystick input

    def send_control_data(self):       
        turning_value = int(self.turningPos * 45)
        forward_value = int(self.forwardPos * 100)
        try:
            self.serial_port.write("TURN\n".encode('ascii'))
            self.serial_port.write(str(turning_value).encode('ascii'))
            self.serial_port.write("\n".encode('ascii'))
            self.serial_port.write("FORW\n".encode('ascii'))
            self.serial_port.write(str(forward_value).encode('ascii'))
            self.serial_port.write("\n".encode('ascii'))
        except Exception as e:
            self.get_logger().error(f'Error sending turning value: {e}')    
        
    def read_serial_data(self):
        if self.serial_port.in_waiting > 0:
            try:
                data = self.serial_port.readline().decode('ascii').strip()
                msg = String()
                msg.data = data
                self.publisher_.publish(msg)
                self.get_logger().info(f'Read serial data: "{msg.data}"')
            except Exception as e:
                self.get_logger().error(f'Error reading serial data: {e}')

def main(args=None):
    rclpy.init(args=args)
    node = SerialPublisherSubscriber()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()