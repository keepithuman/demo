#!/usr/bin/env python3
"""
Netmiko Multi-Device Example
===========================

This script demonstrates how to manage multiple network devices
using Netmiko with threading for improved performance.

Requirements:
    pip install netmiko
"""

import json
import getpass
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoTimeoutException, NetmikoAuthenticationException
import logging
from typing import Dict, List, Any
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(threadName)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class MultiDeviceManager:
    """
    Manages connections and commands across multiple network devices
    """
    
    def __init__(self, credentials: Dict[str, str]):
        """
        Initialize the multi-device manager
        
        Args:
            credentials (Dict[str, str]): Common credentials for devices
        """
        self.credentials = credentials
        self.results = {}
        self.lock = threading.Lock()
    
    def connect_and_execute(self, device_config: Dict[str, Any], commands: List[str]) -> Dict[str, Any]:
        """
        Connect to a device and execute commands
        
        Args:
            device_config (Dict[str, Any]): Device configuration parameters
            commands (List[str]): List of commands to execute
            
        Returns:
            Dict[str, Any]: Results dictionary with device info and command outputs
        """
        device_config.update(self.credentials)
        device_name = device_config.get('host', 'Unknown')
        
        result = {
            'device': device_name,
            'success': False,
            'error': None,
            'commands': {},
            'timestamp': datetime.now().isoformat()
        }
        
        try:
            logger.info(f"Connecting to {device_name}")
            
            with ConnectHandler(**device_config) as connection:
                result['success'] = True
                logger.info(f"Successfully connected to {device_name}")
                
                for command in commands:
                    try:
                        logger.info(f"Executing '{command}' on {device_name}")
                        output = connection.send_command(command)
                        result['commands'][command] = output
                        logger.info(f"Command '{command}' completed on {device_name}")
                    except Exception as cmd_error:
                        logger.error(f"Command '{command}' failed on {device_name}: {cmd_error}")
                        result['commands'][command] = f"ERROR: {str(cmd_error)}"
        
        except NetmikoTimeoutException:
            error_msg = f"Connection timeout to {device_name}"
            logger.error(error_msg)
            result['error'] = error_msg
        except NetmikoAuthenticationException:
            error_msg = f"Authentication failed for {device_name}"
            logger.error(error_msg)
            result['error'] = error_msg
        except Exception as e:
            error_msg = f"Unexpected error with {device_name}: {str(e)}"
            logger.error(error_msg)
            result['error'] = error_msg
        
        return result
    
    def execute_on_devices(self, devices: List[Dict], commands: List[str], max_threads: int = 5) -> Dict[str, Any]:
        """
        Execute commands on multiple devices concurrently
        
        Args:
            devices (List[Dict]): List of device configurations
            commands (List[str]): Commands to execute on all devices
            max_threads (int): Maximum number of concurrent threads
            
        Returns:
            Dict[str, Any]: Aggregated results from all devices
        """
        results = {}
        
        with ThreadPoolExecutor(max_workers=max_threads) as executor:
            # Submit tasks for each device
            future_to_device = {
                executor.submit(self.connect_and_execute, device, commands): device
                for device in devices
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_device):
                device = future_to_device[future]
                try:
                    result = future.result()
                    results[result['device']] = result
                except Exception as e:
                    device_name = device.get('host', 'Unknown')
                    logger.error(f"Task failed for {device_name}: {e}")
                    results[device_name] = {
                        'device': device_name,
                        'success': False,
                        'error': str(e),
                        'commands': {},
                        'timestamp': datetime.now().isoformat()
                    }
        
        return results


def load_devices_from_json(filename: str) -> List[Dict]:
    """
    Load device configurations from a JSON file
    
    Args:
        filename (str): Path to the JSON file
        
    Returns:
        List[Dict]: List of device configurations
    """
    try:
        with open(filename, 'r') as f:
            devices = json.load(f)
        return devices
    except FileNotFoundError:
        logger.error(f"Device file {filename} not found")
        return []
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in {filename}: {e}")
        return []


def create_sample_devices_file():
    """
    Create a sample devices.json file
    """
    sample_devices = [
        {
            "host": "192.168.1.1",
            "device_type": "cisco_ios",
            "port": 22,
            "timeout": 20
        },
        {
            "host": "192.168.1.2", 
            "device_type": "cisco_ios",
            "port": 22,
            "timeout": 20
        },
        {
            "host": "192.168.1.3",
            "device_type": "cisco_nxos",
            "port": 22,
            "timeout": 20
        }
    ]
    
    with open('devices.json', 'w') as f:
        json.dump(sample_devices, f, indent=2)
    
    logger.info("Created sample devices.json file")


def print_results(results: Dict[str, Any]):
    """
    Print formatted results
    
    Args:
        results (Dict[str, Any]): Results from device operations
    """
    print("\n" + "="*80)
    print("MULTI-DEVICE EXECUTION RESULTS")
    print("="*80)
    
    successful_devices = []
    failed_devices = []
    
    for device_name, result in results.items():
        if result['success']:
            successful_devices.append(device_name)
            print(f"\n✓ SUCCESS: {device_name}")
            print(f"  Timestamp: {result['timestamp']}")
            
            for command, output in result['commands'].items():
                print(f"  Command: {command}")
                # Show first few lines of output
                lines = output.split('\n')[:3]
                for line in lines:
                    print(f"    {line}")
                if len(output.split('\n')) > 3:
                    print(f"    ... ({len(output.split('\n'))} total lines)")
        else:
            failed_devices.append(device_name)
            print(f"\n✗ FAILED: {device_name}")
            print(f"  Error: {result['error']}")
            print(f"  Timestamp: {result['timestamp']}")
    
    print(f"\n" + "="*80)
    print(f"SUMMARY: {len(successful_devices)} successful, {len(failed_devices)} failed")
    print("="*80)


def backup_configurations(devices: List[Dict], credentials: Dict[str, str]):
    """
    Backup configurations from multiple devices
    
    Args:
        devices (List[Dict]): List of device configurations
        credentials (Dict[str, str]): Device credentials
    """
    manager = MultiDeviceManager(credentials)
    
    # Commands to backup configuration
    backup_commands = ["show running-config"]
    
    print("Starting configuration backup...")
    results = manager.execute_on_devices(devices, backup_commands, max_threads=3)
    
    # Save configurations to files
    for device_name, result in results.items():
        if result['success'] and 'show running-config' in result['commands']:
            filename = f"backup_{device_name.replace('.', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            try:
                with open(filename, 'w') as f:
                    f.write(f"# Configuration backup for {device_name}\n")
                    f.write(f"# Backup timestamp: {result['timestamp']}\n\n")
                    f.write(result['commands']['show running-config'])
                
                logger.info(f"Configuration backup saved to {filename}")
            except Exception as e:
                logger.error(f"Failed to save backup for {device_name}: {e}")


def main():
    """
    Main function demonstrating multi-device operations
    """
    print("Netmiko Multi-Device Example")
    print("="*50)
    
    # Check if devices.json exists, create sample if not
    try:
        devices = load_devices_from_json('devices.json')
        if not devices:
            print("No devices found. Creating sample devices.json file...")
            create_sample_devices_file()
            print("Please edit devices.json with your actual device information and run again.")
            return
    except:
        create_sample_devices_file()
        print("Created sample devices.json file. Please edit with your device information and run again.")
        return
    
    # Get credentials
    print(f"\nFound {len(devices)} devices in configuration")
    username = input("Username: ")
    password = getpass.getpass("Password: ")
    credentials = {"username": username, "password": password}
    
    # Initialize manager
    manager = MultiDeviceManager(credentials)
    
    # Define commands to execute
    commands = [
        "show version",
        "show ip interface brief",
        "show inventory"
    ]
    
    print(f"\nExecuting commands on {len(devices)} devices...")
    print(f"Commands: {', '.join(commands)}")
    
    # Execute commands
    results = manager.execute_on_devices(devices, commands, max_threads=3)
    
    # Display results
    print_results(results)
    
    # Option to backup configurations
    backup_choice = input("\nWould you like to backup configurations? (y/n): ").lower()
    if backup_choice == 'y':
        backup_configurations(devices, credentials)
    
    # Save results to JSON
    results_filename = f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    try:
        with open(results_filename, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\nDetailed results saved to {results_filename}")
    except Exception as e:
        logger.error(f"Failed to save results: {e}")


if __name__ == "__main__":
    main()