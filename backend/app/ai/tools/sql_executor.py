from datetime import date
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.orm import Session


class SQLExecutor:
    """
    Executes validated SQL queries.
    """

    @staticmethod
    def execute(
        *,
        db: Session,
        sql: str,
    ) -> list[dict]:
        """
        Execute a validated SQL query.
        """

        result = db.execute(
            text(sql),
        )

        rows = []

        for row in result:

            values = {}

            for key, value in row._mapping.items():

                if isinstance(
                    value,
                    (
                        datetime,
                        date,
                        Decimal,
                        UUID,
                    ),
                ):
                    values[key] = str(value)
                else:
                    values[key] = value

            rows.append(values)

        return rows