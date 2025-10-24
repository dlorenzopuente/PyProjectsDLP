import customlogger

def main():
    logger = customlogger.setup_logging("Test App")
    logger.debug("Este es un mensaje de debug de ejemplo.", extra = {"user": "test_user", "action": "debug_test"})
    logger.info("Este es un mensaje de info de ejemplo.")
    logger.warning("Este es un mensaje de advertencia de ejemplo.")
    logger.error("Este es un mensaje de error de ejemplo.")        
    logger.critical("Este es un mensaje crítico de ejemplo.")   

if __name__ == "__main__":
    main()

