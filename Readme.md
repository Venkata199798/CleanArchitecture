#core → This will hold the "domain" or "business logic" part of clean architecture (things that don't depend on DB or API).
#entities → Sub-folder for domain models (like User class later).
#adapters → for database repositories and auth logic
#frameworks → for FastAPI-specific things (routers, settings, DI)
#sqlalchemy → The ORM (Object-Relational Mapper) we'll use to talk to SQL Server
#pyodbc → The driver that lets Python connect to SQL Server via ODBC
#pyjwt → the library to create, sign, and verify JWT tokens.
