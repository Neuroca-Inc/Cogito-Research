"""Critique module package."""

from .main import critique_goal_document
from .pipeline_input import PipelineInput, ensure_pipeline_input

__all__ = ["critique_goal_document", "PipelineInput", "ensure_pipeline_input"]
