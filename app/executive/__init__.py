"""Ocean Personal Executive Staff Subsystem.

Provides the 4-Mind Executive Suite coordinated by the Chief of Staff:
- Investment Advisor (Capital allocation & opportunity cost)
- Executive Coach (Socratic inquiry & accountability)
- Operations Manager (Scheduling & execution mechanics)
- Devil's Advocate (Red-team pre-mortems & disconfirming evidence)
"""

from app.executive.chief_of_staff import ChiefOfStaff, chief_of_staff
from app.executive.coach import ExecutiveCoach, executive_coach
from app.executive.council import ExecutiveCouncilDeliberation, ExecutiveCouncilFormatter, council_formatter
from app.executive.devils_advocate import DevilsAdvocate, devils_advocate
from app.executive.investment_advisor import InvestmentAdvisor, investment_advisor
from app.executive.operations_manager import OperationsManager, operations_manager

__all__ = [
    "ChiefOfStaff",
    "chief_of_staff",
    "ExecutiveCoach",
    "executive_coach",
    "OperationsManager",
    "operations_manager",
    "DevilsAdvocate",
    "devils_advocate",
    "InvestmentAdvisor",
    "investment_advisor",
    "ExecutiveCouncilDeliberation",
    "ExecutiveCouncilFormatter",
    "council_formatter",
]
