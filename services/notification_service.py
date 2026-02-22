"""
Notification Service

Note: The primary notification creation logic is now in attendance_service.py
to keep notification triggers co-located with the events that trigger them.

This module is kept for potential future notification utilities.
"""

from sqlalchemy.orm import Session
from models.notification import Notification
