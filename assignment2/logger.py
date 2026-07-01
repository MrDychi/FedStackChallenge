from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

class Logger:
    """Handles logging and file writing for errors"""

    def __init__(self, module_name: str, date: str):
        self.name = module_name
        
        # intialize file
        self.date = date
        module_dir = Path(__file__).parent
        self.output_file = module_dir / f"error_{self.date}.log"

        # ensure the log file is created
        try:
            with open(self.output_file, "w"):
                pass
        except Exception as e:
            print(f"Logged failed to create log file. {e}")

    def error(self, message):
        """
        Write error log to file
        Arguments:
            message: str = Message to be logged
        Return:
            None
        """
        # generate full log line
        timestamp = datetime.now(ZoneInfo("America/Los_Angeles")).strftime('%Y%m%d %H:%M:%S.%f')[:-3]
        name = self.name
        logged_message = f"{timestamp} - {name} - [ERROR] {message}"

        # write the log
        try:
            with open(self.output_file, "a") as f:
                f.write(logged_message)
        except Exception as e:
            print(f"Failed to log message: {message}")

        # show in terminal as well
        print(logged_message)
        return


