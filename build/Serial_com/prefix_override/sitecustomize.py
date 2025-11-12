import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/chanky/ros2_ws/src/Serial_com/install/Serial_com'
