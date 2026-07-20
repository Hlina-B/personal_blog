from flask import jsonify

def error_return(e: Exception):
    response = jsonify(str(e))
    if isinstance(e, (ValueError, AttributeError, KeyError)):
        return response, 400
    return response, 500