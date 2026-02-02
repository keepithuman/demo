#!/usr/bin/env python3
"""
Netmiko Example Script
=====================

This script demonstrates common network automation tasks using Netmiko:
- Connecting to network devices
- Executing show commands
- Sending configuration commands
- Error handling and best practices

Requirements:
    pip install netmiko

Author: Network Automation Example
"""

import getpass
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoTimeoutException, NetmikoAuthenticationException
import logging
import json
from typing import Dict, List, Optional


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class NetworkDevice:
    """
    A wrapper class for Netmiko connections with enhanced functionality
    """
    
    def __init__(self, device_params: Dict):
        """
        Initialize the network device connection
        
        Args:
            device_params (Dict): Dictionary containing device connection parameters
        """
        self.device_params = device_params
        self.connection = None
    
    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()
    
    def connect(self) -> bool:
        """
        Establish connection to the network device
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            logger.info(f"Connecting to {self.device_params['host']}")
            self.connection = ConnectHandler(**self.device_params)
            logger.info("Connection established successfully")
            return True
        except NetmikoTimeoutException:
            logger.error("Connection timeout - check IP address and connectivity")
            return False
        except NetmikoAuthenticationException:
            logger.error("Authentication failed - check username and password")
            return False
        except Exception as e:
            logger.error(f"Connection failed: {str(e)}")
            return False
    
    def disconnect(self):
        """Disconnect from the network device"""
        if self.connection:
            self.connection.disconnect()
            logger.info("Disconnected from device")
    
    def send_command(self, command: str, use_textfsm: bool = False) -> Optional[str]:
        """
        Send a show command to the device
        
        Args:
            command (str): Command to execute
            use_textfsm (bool): Whether to use TextFSM parsing
            
        Returns:
            Optional[str]: Command output or None if failed
        """
        try:
            if not self.connection:
                logger.error("No active connection")
                return None
            
            logger.info(f"Executing command: {command}")
            output = self.connection.send_command(command, use_textfsm=use_textfsm)
            return output
        except Exception as e:
            logger.error(f"Command execution failed: {str(e)}")
            return None
    
    def send_config_commands(self, commands: List[str], exit_config_mode: bool = True) -> Optional[str]:
        """
        Send configuration commands to the device
        
        Args:
            commands (List[str]): List of configuration commands
            exit_config_mode (bool): Whether to exit config mode after
            
        Returns:
            Optional[str]: Command output or None if failed
        """
        try:
            if not self.connection:
                logger.error("No active connection")
                return None
            
            logger.info(f"Sending configuration commands: {commands}")
            output = self.connection.send_config_set(commands, exit_config_mode=exit_config_mode)
            return output
        except Exception as e:
            logger.error(f"Configuration failed: {str(e)}")
            return None
    
    def save_config(self) -> bool:
        """
        Save the running configuration
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            if not self.connection:
                logger.error("No active connection")
                return False
            
            logger.info("Saving configuration")
            self.connection.save_config()
            logger.info("Configuration saved successfully")
            return True
        except Exception as e:
            logger.error(f"Save configuration failed: {str(e)}")
            return False


def get_device_credentials() -> Dict[str, str]:
    """
    Prompt user for device credentials
    
    Returns:
        Dict[str, str]: Dictionary containing username and password
    """
    username = input("Username: ")
    password = getpass.getpass("Password: ")
    return {"username": username, "password": password}


def demo_basic_commands(device: NetworkDevice):
    """
    Demonstrate basic show commands
    
    Args:
        device (NetworkDevice): Connected network device
    """
    print("\n" + "="*50)
    print("BASIC SHOW COMMANDS DEMO")
    print("="*50)
    
    # Common show commands
    commands = [
        "show version",
        "show ip interface brief",
        "show running-config | include hostname",
        "show inventory"
    ]
    
    for command in commands:
        print(f"\n--- {command} ---")
        output = device.send_command(command)
        if output:
            # Limit output for demonstration
            lines = output.split('\n')[:10]
            print('\n'.join(lines))
            if len(output.split('\n')) > 10:
                print("... (output truncated)")


def demo_configuration_changes(device: NetworkDevice):
    """
    Demonstrate configuration changes
    
    Args:
        device (NetworkDevice): Connected network device
    """
    print("\n" + "="*50)
    print("CONFIGURATION DEMO")
    print("="*50)
    
    # Example configuration commands (modify as needed for your environment)
    config_commands = [
        "interface loopback100",
        "description Created by Netmiko automation script",
        "ip address 192.168.100.1 255.255.255.0",
        "no shutdown"
    ]
    
    print(f"Sending configuration commands: {config_commands}")
    
    # Send configuration
    output = device.send_config_commands(config_commands)
    if output:
        print("Configuration output:")
        print(output)
    
    # Verify the configuration
    print("\nVerifying configuration...")
    verification = device.send_command("show running-config interface loopback100")
    if verification:
        print("Interface configuration:")
        print(verification)
    
    # Cleanup - remove the test interface
    cleanup_commands = [
        "no interface loopback100"
    ]
    
    print("\nCleaning up test configuration...")
    device.send_config_commands(cleanup_commands)


def demo_textfsm_parsing(device: NetworkDevice):
    """
    Demonstrate TextFSM parsing for structured data
    
    Args:
        device (NetworkDevice): Connected network device
    """
    print("\n" + "="*50)
    print("TEXTFSM PARSING DEMO")
    print("="*50)
    
    # Get structured data using TextFSM
    output = device.send_command("show ip interface brief", use_textfsm=True)
    
    if output and isinstance(output, list):
        print("Parsed interface data:")
        for interface in output:
            if isinstance(interface, dict):
                print(f"Interface: {interface.get('INTF', 'N/A')}, "
                      f"IP: {interface.get('IPADDR', 'N/A')}, "
                      f"Status: {interface.get('STATUS', 'N/A')}")
    else:
        print("TextFSM parsing not available or no structured data returned")


def main():
    """
    Main function to demonstrate Netmiko functionality
    """
    print("Netmiko Network Automation Example")
    print("=" * 50)
    
    # Device connection parameters
    # Modify these parameters for your environment
    device_params = {
        'device_type': 'cisco_ios',  # Change based on your device type
        'host': '192.168.1.1',       # Change to your device IP
        'port': 22,                  # SSH port
    }
    
    # Get credentials from user
    credentials = get_device_credentials()
    device_params.update(credentials)
    
    # Additional optional parameters
    device_params.update({
        'timeout': 20,
        'session_timeout': 60,
        'banner_timeout': 15,
        'conn_timeout': 10,
    })
    
    # Use context manager for automatic connection cleanup
    try:
        with NetworkDevice(device_params) as device:
            if device.connection:
                # Run demonstrations
                demo_basic_commands(device)
                demo_textfsm_parsing(device)
                
                # Uncomment the following line to demo configuration changes
                # WARNING: This will make changes to your device!
                # demo_configuration_changes(device)
                
                print("\n" + "="*50)
                print("Demo completed successfully!")
                print("="*50)
            else:
                print("Failed to establish connection")
    
    except KeyboardInterrupt:
        print("\nScript interrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")


# Example of different device types and their parameters
DEVICE_EXAMPLES = {
    'cisco_ios': {
        'device_type': 'cisco_ios',
        'host': '192.168.1.1',
        'username': 'admin',
        'password': 'password',
        'secret': 'enable_password',  # For enable mode
    },
    'cisco_nxos': {
        'device_type': 'cisco_nxos',
        'host': '192.168.1.2',
        'username': 'admin',
        'password': 'password',
    },
    'arista_eos': {
        'device_type': 'arista_eos',
        'host': '192.168.1.3',
        'username': 'admin',
        'password': 'password',
    },
    'juniper_junos': {
        'device_type': 'juniper_junos',
        'host': '192.168.1.4',
        'username': 'admin',
        'password': 'password',
    },
    'hp_comware': {
        'device_type': 'hp_comware',
        'host': '192.168.1.5',
        'username': 'admin',
        'password': 'password',
    }
}


if __name__ == "__main__":
    main()