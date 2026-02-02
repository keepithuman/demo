# Ansible Network Automation

This directory contains Ansible playbooks for network device automation and configuration management.

## Files Overview

- `playbook.yml` - Main network automation playbook with multiple tasks
- `simple_playbook.yml` - Basic connectivity and status check playbook  
- `inventory.ini` - Inventory file defining network devices
- `ansible.cfg` - Ansible configuration settings
- `templates/network_report.j2` - Template for generating network reports

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Update the inventory file (`inventory.ini`) with your actual network device information:
```ini
[network_devices]
switch01 ansible_host=192.168.1.10
router01 ansible_host=192.168.1.1
```

3. Update device credentials (use Ansible Vault for production):
```bash
# Create encrypted password file
ansible-vault create group_vars/all/vault.yml
```

## Usage

### Run the simple connectivity check:
```bash
ansible-playbook simple_playbook.yml
```

### Run the full network automation playbook:
```bash
ansible-playbook playbook.yml
```

### Run specific tasks using tags:
```bash
# Only gather facts
ansible-playbook playbook.yml --tags facts

# Only configure NTP
ansible-playbook playbook.yml --tags ntp

# Show configuration
ansible-playbook playbook.yml --tags show_config
```

### Test connectivity to devices:
```bash
ansible network_devices -m ping
```

## Security Notes

- **Never commit passwords in plain text**
- Use Ansible Vault for sensitive data:
```bash
ansible-vault create group_vars/all/vault.yml
```
- Consider using SSH keys instead of passwords where possible

## Customization

1. **Device Types**: Update `ansible_network_os` in inventory for different device types:
   - `ios` - Cisco IOS/IOS-XE
   - `eos` - Arista EOS  
   - `nxos` - Cisco NEXUS
   - `junos` - Juniper JUNOS

2. **Add More Tasks**: Extend the playbooks with additional configuration tasks as needed

3. **Reporting**: The playbook generates reports in the `reports/` directory

## Troubleshooting

1. **Connection Issues**: Check device IP, credentials, and SSH/HTTPS access
2. **Module Not Found**: Ensure you have the correct Ansible collections installed
3. **Authentication**: Verify credentials and enable passwords are correct

## Example Commands

```bash
# Check syntax
ansible-playbook playbook.yml --syntax-check

# Dry run (check mode)
ansible-playbook playbook.yml --check

# Run with increased verbosity
ansible-playbook playbook.yml -vvv

# Run on specific hosts
ansible-playbook playbook.yml --limit switch01
```