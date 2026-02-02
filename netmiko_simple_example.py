#!/usr/bin/env python3
"""
Simple Netmiko Example
=====================

A basic example showing how to connect to a network device and run commands.
Perfect for beginners getting started with network automation.

Requirements:
    pip install netmiko
"""

from netmiko import ConnectHandler
import getpass


def simple_connection_example():
    """
    Simple example of connecting to a device and running commands
    """
    
    # Define device parameters
    device = {
        'device_type': 'cisco_ios',    # Change this to match your device
        'host': '192.168.1.1',         # Change this to your device IP
        'username': input("Username: "),
        'password': getpass.getpass("Password: "),
        'port': 22,                    # SSH port
        'timeout': 20,
    }
    
    # Connect to the device
    print("Connecting to device...")
    try:
        connection = ConnectHandler(**device)
        print("Connected successfully!")
        
        # Send a command and get the output
        output = connection.send_command('show version')
        print("\n--- Show Version Output ---")
        print(output[:500])  # Print first 500 characters
        
        # Send another command
        output = connection.send_command('show ip interface brief')
        print("\n--- Show IP Interface Brief ---")
        print(output)
        
        # Disconnect
        connection.disconnect()
        print("\nDisconnected from device")
        
    except Exception as e:
        print(f"Connection failed: {e}")


def configuration_example():
    """
    Example showing how to send configuration commands
    """
    
    device = {
        'device_type': 'cisco_ios',
        'host': '192.168.1.1',
        'username': input("Username: "),
        'password': getpass.getpass("Password: "),
        'port': 22,
        'timeout': 20,
    }
    
    try:
        print("Connecting to device...")
        connection = ConnectHandler(**device)
        print("Connected!")
        
        # Configuration commands to send
        config_commands = [
            'interface loopback 99',
            'description Test interface created by Python',
            'ip address 10.99.99.1 255.255.255.0',
            'no shutdown'
        ]
        
        print("Sending configuration commands...")
        output = connection.send_config_set(config_commands)
        print(output)
        
        # Verify the configuration
        verify_output = connection.send_command('show running-config interface loopback 99')
        print("\n--- Configuration Verification ---")
        print(verify_output)
        
        # Clean up - remove the test interface
        print("Cleaning up...")
        connection.send_config_set(['no interface loopback 99'])
        
        connection.disconnect()
        print("Done!")
        
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    print("Netmiko Simple Example")
    print("=" * 30)
    
    choice = input("\nChoose example:\n1. Simple connection and show commands\n2. Configuration example\nEnter choice (1 or 2): ")
    
    if choice == "1":
        simple_connection_example()
    elif choice == "2":
        configuration_example()
    else:
        print("Invalid choice")