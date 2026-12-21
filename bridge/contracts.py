from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class TaskRequest(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    prompt: str = Field(min_length=1, max_length=8000, pattern=r'\S')
    session_id: str | None = Field(default=None, pattern=r'^[a-f0-9]{32}$')
    agent: str = Field(default='auto',min_length=1,max_length=64)
    mode: Literal['auto','fast','balanced','smart','coding'] = 'auto'
    private: bool = False
    spoken: bool = False
    observations: str | None = Field(default=None,max_length=2400)
    window_ref: str | None = Field(default=None,pattern=r'^\([0-9]{1,15}, [0-9]{1,10}\)$')
    project_dir: str | None = Field(default=None,min_length=3,max_length=512)
    selected_model: str | None = Field(default=None, min_length=3, max_length=200)
