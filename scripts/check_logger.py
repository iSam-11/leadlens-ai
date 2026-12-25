from src.logger import get_logger


logger = get_logger("logger_test")

logger.debug("Debug message")
logger.info("Application started")
logger.warning("Sample warning")
logger.error("Sample error")
logger.critical("Sample critical error")

print("\n--- Logger Check Complete ---")