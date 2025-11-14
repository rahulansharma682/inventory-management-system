"""
Inventory Management System
----------------------------
Main entry point for the application.

This is a desktop inventory management application built with:
- Python 3
- MySQL (RDBMS)
- Tkinter (GUI)
- mysql-connector-python (Database connector)

Author: Portfolio Project
Version: 1.0.0
"""

import sys
import gui


def main():
    """
    Main entry point for the Inventory Management System.
    Launches the Tkinter GUI application.
    """
    print("="*60)
    print("Inventory Management System")
    print("="*60)
    print("\nStarting application...")

    try:
        # Run the GUI application
        gui.run_app()

    except KeyboardInterrupt:
        print("\n\nApplication interrupted by user.")
        sys.exit(0)

    except Exception as e:
        print(f"\n\nFatal error: {e}")
        print("\nPlease check:")
        print("1. MySQL server is running")
        print("2. Database credentials in config.py are correct")
        print("3. Database schema has been created (run schema.sql)")
        sys.exit(1)


if __name__ == "__main__":
    main()
