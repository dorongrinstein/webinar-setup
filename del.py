#!/usr/bin/env python3
import subprocess
import sys

def get_deletion_range():
    """
    Prompt user for the deletion range
    """
    print("=" * 60)
    print("GVC Deletion Script - Range Configuration")
    print("=" * 60)
    
    # Get start index
    while True:
        try:
            start_input = input("Enter START index number: ").strip()
            if not start_input:
                print("Error: START index is required!")
                continue
            start_index = int(start_input)
            if start_index < 0:
                print("Error: START index must be non-negative!")
                continue
            break
        except ValueError:
            print("Error: START index must be a valid integer!")
            continue
    
    # Get end index
    while True:
        try:
            end_input = input("Enter END index number: ").strip()
            if not end_input:
                print("Error: END index is required!")
                continue
            end_index = int(end_input)
            if end_index < start_index:
                print(f"Error: END index must be >= START index ({start_index})!")
                continue
            break
        except ValueError:
            print("Error: END index must be a valid integer!")
            continue
    
    return start_index, end_index

def delete_gvc_instances():
    """Delete GVC instances in the specified range"""
    
    # Get deletion range from user
    start_index, end_index = get_deletion_range()
    
    print(f"\nWill delete instances from develeap-{start_index} to develeap-{end_index}")
    confirm = input("Do you want to proceed? (y/N): ").strip().lower()
    if confirm not in ['y', 'yes']:
        print("Deletion cancelled.")
        return 0
    
    failed_deletions = []
    successful_deletions = []
    total_instances = end_index - start_index + 1
    
    print(f"\nProceeding with deletion of {total_instances} instances...")
    print("-" * 50)
    
    for i in range(start_index, end_index + 1):
        instance_name = f"develeap-{i}"
        command = ["cpln", "gvc", "delete", instance_name]
        
        print(f"Deleting {instance_name}...")
        
        try:
            # Run the command
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=False  # Don't raise exception on non-zero exit
            )
            
            if result.returncode == 0:
                print(f"✓ Successfully deleted {instance_name}")
                successful_deletions.append(instance_name)
            else:
                print(f"✗ Failed to delete {instance_name}")
                print(f"  Error: {result.stderr.strip()}")
                failed_deletions.append(instance_name)
                
        except Exception as e:
            print(f"✗ Exception occurred while deleting {instance_name}: {e}")
            failed_deletions.append(instance_name)
    
    # Summary
    print("\n" + "="*50)
    print("DELETION SUMMARY")
    print("="*50)
    print(f"Total instances processed: {total_instances}")
    print(f"Successful deletions: {len(successful_deletions)}")
    print(f"Failed deletions: {len(failed_deletions)}")
    
    if successful_deletions:
        print(f"\nSuccessfully deleted:")
        for instance in successful_deletions:
            print(f"  - {instance}")
    
    if failed_deletions:
        print(f"\nFailed to delete:")
        for instance in failed_deletions:
            print(f"  - {instance}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = delete_gvc_instances()
    sys.exit(exit_code)
