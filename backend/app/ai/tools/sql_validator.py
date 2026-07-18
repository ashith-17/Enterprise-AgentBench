class SQLValidator:
    """
    Validates generated SQL before execution.
    """

    BLOCKED_KEYWORDS = {
        "INSERT",
        "UPDATE",
        "DELETE",
        "DROP",
        "ALTER",
        "TRUNCATE",
        "CREATE",
        "GRANT",
        "REVOKE",
        "MERGE",
        "CALL",
        "EXEC",
        "EXECUTE",
        "COPY",
    }

    BLOCKED_PATTERNS = [
        "--",
        "/*",
        "*/",
        ";",
        "PG_SLEEP",
        "INFORMATION_SCHEMA",
        "PG_CATALOG",
    ]

    @classmethod
    def validate(
        cls,
        sql: str,
    ) -> None:
        """
        Raise an exception if SQL is unsafe.
        """

        normalized = sql.upper().strip()

        # ------------------------------------------
        # Must start with SELECT
        # ------------------------------------------

        if not normalized.startswith("SELECT"):
            raise ValueError(
                "Only SELECT statements are allowed."
            )

        # ------------------------------------------
        # Block dangerous keywords
        # ------------------------------------------

        for keyword in cls.BLOCKED_KEYWORDS:

            if keyword in normalized:

                raise ValueError(
                    f"Blocked SQL statement detected: {keyword}"
                )

        # ------------------------------------------
        # Block SQL injection patterns
        # ------------------------------------------

        for pattern in cls.BLOCKED_PATTERNS:

            if pattern in normalized:

                raise ValueError(
                    f"Blocked SQL pattern detected: {pattern}"
                )

        # ------------------------------------------
        # Prevent multiple statements
        # ------------------------------------------

        if normalized.count("SELECT") > 1:

            raise ValueError(
                "Multiple SQL statements are not allowed."
            )