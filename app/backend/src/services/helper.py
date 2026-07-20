

def get_id(data: dict) -> int:
    return max(data.keys(), default=0) + 1