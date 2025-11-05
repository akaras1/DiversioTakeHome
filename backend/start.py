#!/usr/bin/env python
"""
Startup script for the Manager Alerts backend.
This script runs migrations and seeds data before starting the server.
"""
import subprocess
import sys

def run_command(command):
    """Run a command and print output."""
    print(f"Running: {' '.join(command)}")
    result = subprocess.run(command, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(result.stderr, file=sys.stderr)
    if result.returncode != 0:
        print(f"Command failed with return code {result.returncode}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    # Run migrations
    print("=" * 50)
    print("Running migrations...")
    print("=" * 50)
    run_command(["python", "manage.py", "migrate", "--run-syncdb"])

    # Seed data
    print("\n" + "=" * 50)
    print("Seeding database...")
    print("=" * 50)
    run_command(["python", "manage.py", "seed_data"])

    # Start development server
    print("\n" + "=" * 50)
    print("Starting development server...")
    print("=" * 50)
    subprocess.run(["python", "manage.py", "runserver"])
