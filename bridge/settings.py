from dataclasses import dataclass
import tomllib

from bridge.runtime import ROOT


@dataclass(frozen=True)
class Settings:
    host: str = '127.0.0.1'
    port: int = 8765
    max_pending_tasks: int = 16
    max_turns: int = 6
    max_tool_calls: int = 8
    task_timeout_seconds: int = 180
    max_output_tokens: int = 512
    history_messages: int = 12
    retention_days: int = 30
    default_private: bool = True
    allowlist: tuple = ('system_resources', 'model_inventory')

    def __post_init__(self):
        if self.host != '127.0.0.1':
            raise ValueError('The backend must bind to loopback')
        bounds = {'port': (1024,65535), 'max_pending_tasks': (1,64), 'max_turns': (1,12),
                  'max_tool_calls': (1,16), 'task_timeout_seconds': (10,600),
                  'max_output_tokens': (1,512), 'history_messages': (0,30), 'retention_days': (1,365)}
        for name, (low, high) in bounds.items():
            value = getattr(self,name)
            if type(value) is not int or not low <= value <= high:
                raise ValueError(f'Invalid backend setting: {name}')
        if type(self.default_private) is not bool:
            raise ValueError('default_private must be boolean')
        if set(self.allowlist) - {'system_resources','model_inventory','knowledge_search','process_inventory','service_inventory','open_url','launch_app','window_action','openjarvis_all','ankit_all'}:
            raise ValueError('Unknown tool in allowlist')


def load_settings():
    with (ROOT / 'config' / 'backend.toml').open('rb') as f:
        data = tomllib.load(f)
    return Settings(**data.get('backend',{}), allowlist=tuple(data.get('tools',{}).get('allowlist',[])))
