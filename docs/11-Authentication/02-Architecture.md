Authentication Module

                    Client
                       │
                       ▼
               Authentication API
                       │
                       ▼
           Authentication Service
               │              │
               ▼              ▼
      Password Service    JWT Service
               │              │
               └──────┬───────┘
                      ▼
               User Repository
                      │
                      ▼
                 PostgreSQL