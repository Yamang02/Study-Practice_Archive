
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

def ask_save_config(save_config_func):
    """
    설정 저장 여부를 묻고 저장하는 유틸리티 함수
    
    Args:
        save_config_func: 설정 저장 함수 (호출 가능한 객체)
    
    Returns:
        bool: 저장 여부
    """
    save_choice = input("설정을 파일에 저장하시겠습니까? (y/n): ").strip().lower()
    if save_choice in ['y', 'yes', '예']:
        save_config_func()
        return True
    return False
