#!/usr/bin/env python3
"""
Python script to create GVCs with user-specified configuration
"""

import requests
import json
import os
import sys
import subprocess

# API Configuration
API_ENDPOINT = "https://api.cpln.io"

MAIN_LOCATION = "aws-eu-central-1"


def get_user_inputs():
    """
    Prompt user for required configuration inputs
    """
    print("=" * 60)
    print("GVC Creation Script - Configuration Setup")
    print("=" * 60)
    
    # Get ORG_NAME
    org_name = input("Enter ORG_NAME: ").strip()
    if not org_name:
        print("Error: ORG_NAME is required!")
        sys.exit(1)
    
    # Get GVC_BASE_NAME with default
    gvc_base_name = input("Enter GVC_BASE_NAME (default: develeap): ").strip()
    if not gvc_base_name:
        gvc_base_name = "develeap"
    
    # Get CPLN_TOKEN by running the command
    print("\nObtaining CPLN token by running: cpln profile token default")
    try:
        result = subprocess.run(
            ["cpln", "profile", "token", "default"],
            capture_output=True,
            text=True,
            check=True
        )
        cpln_token = result.stdout.strip()
        if not cpln_token:
            print("Error: Failed to obtain CPLN token - command returned empty output!")
            sys.exit(1)
        print("✓ Successfully obtained CPLN token")
    except subprocess.CalledProcessError as e:
        print(f"Error: Failed to run 'cpln profile token default': {e}")
        print(f"Make sure the cpln CLI is installed and you're logged in")
        sys.exit(1)
    except FileNotFoundError:
        print("Error: 'cpln' command not found!")
        print("Please install the Control Plane CLI and make sure it's in your PATH")
        sys.exit(1)
    
    # Get NUMBER_OF_GVCs
    while True:
        try:
            num_gvcs_input = input("Enter NUMBER_OF_GVCs: ").strip()
            if not num_gvcs_input:
                print("Error: NUMBER_OF_GVCs is required!")
                continue
            num_gvcs = int(num_gvcs_input)
            if num_gvcs <= 0:
                print("Error: NUMBER_OF_GVCs must be a positive integer!")
                continue
            break
        except ValueError:
            print("Error: NUMBER_OF_GVCs must be a valid integer!")
            continue
    
    return org_name, gvc_base_name, cpln_token, num_gvcs

def create_gvc(gvc_name, token, org_name, location):
    """
    Create a single GVC using the Control Plane API
    """
    url = f"{API_ENDPOINT}/org/{org_name}/gvc"
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # GVC payload based on the API documentation
    payload = {
        "kind": "gvc",
        "name": gvc_name,
        "description": f"GVC {gvc_name} created by automation script",
        "spec": {
            "staticPlacement": {
                "locationLinks": [location]
            }
        }
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload)
        
        if response.status_code == 201:
            print(f"✓ Successfully created GVC: {gvc_name}")
            return True
        else:
            print(f"✗ Failed to create GVC {gvc_name}: {response.status_code}")
            print(f"  Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"✗ Error creating GVC {gvc_name}: {e}")
        return False

def main():
    """
    Main function to create all GVCs
    """
    # Get user inputs
    org_name, gvc_base_name, cpln_token, num_gvcs = get_user_inputs()
    # Default location - you can modify this as needed
    DEFAULT_LOCATION = f"/org/{org_name}/location/{MAIN_LOCATION}"

    
    # Construct the default location using the provided org name
    location = DEFAULT_LOCATION
    
    print(f"\nCreating {num_gvcs} GVCs in org '{org_name}'...")
    print(f"Using location: {location}")
    print("-" * 50)
    
    success_count = 0
    failed_count = 0
    
    # Create GVCs
    for i in range(num_gvcs):
        gvc_name = f"{gvc_base_name}-{i}"
        
        if create_gvc(gvc_name, cpln_token, org_name, location):
            success_count += 1
        else:
            failed_count += 1
    
    # Summary
    print("-" * 50)
    print(f"Summary:")
    print(f"  Successfully created: {success_count} GVCs")
    print(f"  Failed: {failed_count} GVCs")
    
    if failed_count > 0:
        sys.exit(1)
    else:
        print("All GVCs created successfully!")

if __name__ == "__main__":
    main()
