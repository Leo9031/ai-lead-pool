"""
AI Lead Pool - Sistema di Lead Generation Collaborativo
Pool di agenti AI per identificare e qualificare lead nel settore web.
"""

__version__ = "1.0.0"
__author__ = "AI Lead Pool Team"

from .agents import (
    OrchyAgent,
    EphnaAgent,
    AnalyAgent,
    MonyAgent,
    SelezyAgent,
    PrevyAgent,
    EndyAgent,
    GruppyAgent
)

from .models import Lead, Sector, Proposal, Report

from .utils import DataExporter

__all__ = [
    "OrchyAgent",
    "EphnaAgent",
    "AnalyAgent",
    "MonyAgent",
    "SelezyAgent",
    "PrevyAgent",
    "EndyAgent",
    "GruppyAgent",
    "Lead",
    "Sector",
    "Proposal",
    "Report",
    "DataExporter"
]
