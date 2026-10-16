def validate_log_index(log_index):
    if not isinstance(log_index, int) or log_index < 0:
        raise ValueError("log_index must be a positive number")
