
import json
import numpy as np
import datetime

class CustomJSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, (datetime.datetime, datetime.date)):
            return obj.isoformat()
        elif isinstance(obj, bool):
            return super().default(obj)
        try:
            return super().default(obj)
        except TypeError:
            return str(obj)

def dumps(obj, **kwargs):
    kwargs.setdefault('cls', CustomJSONEncoder)
    kwargs.setdefault('ensure_ascii', False)
    kwargs.setdefault('indent', 4)
    return json.dumps(obj, **kwargs)

def loads(s, **kwargs):
    return json.loads(s, **kwargs)
