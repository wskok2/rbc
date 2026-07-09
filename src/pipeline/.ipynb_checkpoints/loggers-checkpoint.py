import csv
import os
import inspect
from datetime import datetime


class ProcessLogger:
    """
    A logger that appends process execution records to a CSV file (logger.txt).
    Each call to log() writes one row with a timestamp, and automatically
    captures the name of the calling function as the 'source'.
    """

    FIELDNAMES = [
        "create_datetime",
        "process_name",
        "row_count",
        "source",
        "destination",
        "error_count",
        "status",
        "remarks"
    ]

    def __init__(self, log_file: str = "logger.txt"):
        self.log_file = log_file
        self._ensure_header()

    def _ensure_header(self):
        """
        Create the file (and any missing parent directories) with a header
        row if the file doesn't exist yet or is empty.
        """
        # Create parent directory if it doesn't exist
        directory = os.path.dirname(self.log_file)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
    
        file_exists = os.path.isfile(self.log_file)
        if not file_exists or os.path.getsize(self.log_file) == 0:
            with open(self.log_file, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=self.FIELDNAMES)
                writer.writeheader()

    def _get_caller_name(self):
        """
        Inspect the call stack to find the name of the function (and class,
        if applicable) that called .log().
    
        Returns a string like:
            "ClassName.method_name"   - if called from within a class method
            "function_name"           - if called from a plain function
            "<module>"                - if called at module level
            "unknown"                 - if the stack couldn't be inspected
        """
        stack = inspect.stack()
        # stack[0] = _get_caller_name, stack[1] = log(), stack[2] = actual caller
        try:
            caller_frame = stack[2]
            func_name = caller_frame.function
            frame_locals = caller_frame.frame.f_locals
    
            # Check if the caller is an instance method (has 'self')
            if "self" in frame_locals:
                class_name = frame_locals["self"].__class__.__name__
                return f"{class_name}.{func_name}"
    
            # Check if the caller is a classmethod (has 'cls')
            if "cls" in frame_locals:
                class_name = frame_locals["cls"].__name__
                return f"{class_name}.{func_name}"
    
            # Plain function or module-level call
            return func_name
    
        except IndexError:
            return "unknown"
        finally:
            # Avoid reference cycles from stack frames
            del stack
            
    def log(self,  row_count,source, destination, error_count, status, remarks):
        """
        Append a single log entry to the CSV log file.
        The 'source' field is auto-populated with the name of the
        function that called this method.
        """
        row = {
            "create_datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "process_name": self._get_caller_name(),
            "row_count": row_count,
            "source": source,
            "destination": destination,
            "error_count": error_count,
            "status": status,
            "remarks": remarks
        }

        
        with open(self.log_file, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=self.FIELDNAMES)
            writer.writerow(row)