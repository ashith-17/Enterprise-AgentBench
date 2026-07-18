from sqlalchemy import inspect
from sqlalchemy.orm import Session


class SQLSchemaLoader:
    """
    Loads database schema information.
    """

    @staticmethod
    def load(
        db: Session,
    ) -> str:
        """
        Return the database schema
        as formatted text.
        """

        inspector = inspect(
            db.bind,
        )

        schema = []

        for table in inspector.get_table_names():

            schema.append(
                f"Table: {table}"
            )

            columns = inspector.get_columns(
                table,
            )

            for column in columns:

                schema.append(
                    f"  - {column['name']} ({column['type']})"
                )

            schema.append("")

        return "\n".join(schema)