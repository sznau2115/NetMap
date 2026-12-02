import asyncio
import logging
from concurrent.futures import ThreadPoolExecutor

from sqlalchemy.orm import Session

from app.database import get_db
from app.models.device import Device
from app.models.ping_history import PingHistory
from app.schemas.ping import ping_host