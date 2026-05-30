
JWT Authentication:

    Client Login
        │
        ▼
    Server Creates JWT
        │
        ▼
    Returns JWT


For every request:

    Client Sends JWT
        │
        ▼
    Server Verifies JWT
        │
        ▼
    Identifies User