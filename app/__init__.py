"""TaskFlow — a small cloud-ready task-scheduling service.

Package layout:
    models.py     - domain objects (OOP)
    cache.py      - LRU cache (DSA: hash map + doubly linked list)
    scheduler.py  - priority scheduler (DSA: binary min-heap)
    service.py    - application/service layer
    server.py     - HTTP API + static frontend (standard library only)
"""

__version__ = "1.0.0"
