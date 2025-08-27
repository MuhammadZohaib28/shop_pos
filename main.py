"""
Main entry point for Shop POS system.
Initializes the database and starts the GUI application.
"""
import sys
import os
import logging
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Import after adding to path
try:
    from core.config import PROJECT_ROOT, DATABASE_PATH, REPORTS_PATH
    from core.database import init_database
    from ui.app import create_app
except ImportError:
    # Fallback for direct execution
    import core.config as config
    import core.database as database
    import ui.app as app
    PROJECT_ROOT = config.PROJECT_ROOT
    DATABASE_PATH = config.DATABASE_PATH
    REPORTS_PATH = config.REPORTS_PATH
    init_database = database.init_database
    create_app = app.create_app

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(PROJECT_ROOT / 'app.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def initialize_application():
    """Initialize the application and all required components."""
    try:
        logger.info("Starting Shop POS System initialization")
        
        # Ensure required directories exist
        REPORTS_PATH.mkdir(parents=True, exist_ok=True)
        
        # Initialize database
        logger.info("Initializing database...")
        if not init_database():
            logger.error("Failed to initialize database")
            return False
        
        logger.info("Database initialized successfully")
        return True
        
    except Exception as e:
        logger.error(f"Failed to initialize application: {e}")
        return False


def main():
    """Main entry point."""
    try:
        # Initialize application
        if not initialize_application():
            print("Failed to initialize application. Check logs for details.")
            sys.exit(1)
        
        # Create and run GUI application
        logger.info("Starting GUI application")
        app = create_app()
        app.run()
        
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        print(f"An unexpected error occurred: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
