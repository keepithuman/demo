# Netmiko Example Scripts

This repository contains comprehensive examples for using Netmiko, a popular Python library for network automation.

## Files

- `netmiko_example.py` - Comprehensive example with error handling, context managers, and advanced features
- `netmiko_simple_example.py` - Simple beginner-friendly examples
- `requirements.txt` - Python dependencies

## Installation

1. Install the required dependencies:
```bash
pip install -r requirements.txt
```

Or install individually:
```bash
pip install netmiko textfsm paramiko
```

## Usage

### Simple Example
Start with the simple example if you're new to Netmiko:
```bash
python netmiko_simple_example.py
```

### Comprehensive Example
Run the full-featured example:
```bash
python netmiko_example.py
```

## Configuration

Before running the scripts, you need to modify the device parameters:

1. **Device Type**: Change `device_type` to match your network device:
   - `cisco_ios` - Cisco IOS devices
   - `cisco_nxos` - Cisco Nexus devices
   - `arista_eos` - Arista devices
   - `juniper_junos` - Juniper devices
   - `hp_comware` - HP devices
   - And many more...

2. **Host IP**: Change the `host` parameter to your device's IP address

3. **Credentials**: The scripts will prompt for username and password

## Supported Device Types

Netmiko supports many device types including:
- Cisco IOS/IOS-XE
- Cisco NX-OS
- Arista EOS
- Juniper Junos
- HP ProCurve/Comware
- Dell Force10
- Fortinet FortiOS
- Palo Alto PAN-OS
- And many more...

## Features Demonstrated

### Basic Features
- Device connection with error handling
- Executing show commands
- Configuration changes
- Proper connection cleanup

### Advanced Features
- Context managers for automatic cleanup
- TextFSM parsing for structured data
- Logging configuration
- Custom wrapper classes
- Batch operations
- Configuration verification

## Security Considerations

1. **Never hardcode passwords** in your scripts
2. Use environment variables or secure credential storage
3. Implement proper error handling
4. Use SSH keys when possible
5. Validate user inputs

## Example Device Parameters

```python
# Cisco IOS
device = {
    'device_type': 'cisco_ios',
    'host': '192.168.1.1',
    'username': 'admin',
    'password': 'password',
    'secret': 'enable_password',  # For enable mode
    'timeout': 20,
}

# Cisco NX-OS
device = {
    'device_type': 'cisco_nxos',
    'host': '192.168.1.2',
    'username': 'admin',
    'password': 'password',
    'timeout': 20,
}

# Arista EOS
device = {
    'device_type': 'arista_eos',
    'host': '192.168.1.3',
    'username': 'admin',
    'password': 'password',
    'timeout': 20,
}
```

## Common Commands by Platform

### Cisco IOS
```python
commands = [
    'show version',
    'show ip interface brief',
    'show running-config',
    'show inventory',
    'show ip route'
]
```

### Cisco NX-OS
```python
commands = [
    'show version',
    'show interface brief',
    'show running-config',
    'show inventory',
    'show ip route'
]
```

## Error Handling

The examples include comprehensive error handling for:
- Connection timeouts
- Authentication failures
- Command execution errors
- Network connectivity issues

## Best Practices

1. **Use context managers** for automatic connection cleanup
2. **Implement proper logging** for troubleshooting
3. **Handle exceptions** gracefully
4. **Verify configurations** after making changes
5. **Test scripts** in a lab environment first
6. **Use structured data** with TextFSM when possible

## Troubleshooting

### Common Issues

1. **Connection Timeout**: Check IP address and network connectivity
2. **Authentication Failed**: Verify username and password
3. **Command Not Found**: Check device type and command syntax
4. **Permission Denied**: Ensure user has proper privileges

### Debugging

Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Contributing

Feel free to contribute improvements or additional examples!

## License

This code is provided as examples for educational purposes.