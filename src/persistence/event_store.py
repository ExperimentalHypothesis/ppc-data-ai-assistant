import uuid
from uuid import UUID
from typing import Optional, Tuple, List

from src.config import settings

from sqlalchemy.engine import Engine
from sqlalchemy import create_engine, select

from sqlalchemy.dialects.postgresql import insert

from src.persistence.tables.runs import runs_table
from src.persistence.tables.state_snapshots import state_snapshots_table
from src.persistence.tables.state_transitions import state_transitions_table
from src.schemas.events.base import Event


class EventStore:
    def __init__(self, engine: Engine | None = None):
        self.engine = engine or create_engine(settings.postgresql)

    def create_run(self, initial_state: dict) -> uuid.UUID:
        run_id = uuid.uuid4()

        stmt = insert(runs_table).values(
            id=run_id,
            initial_state=initial_state,
        )

        with self.engine.begin() as conn:
            conn.execute(stmt)

        return run_id

    def append_events(
        self,
        run_id: uuid.UUID,
        step: int,
        agent_name: str,
        events: list[Event],
    ) -> None:
        # logger.debug("Appending events %s", events)
        rows = [
            {
                "id": uuid.uuid4(),
                "run_id": run_id,
                "step": step,
                "agent_name": agent_name,
                "event_type": event.event_type,
                "payload": event.model_dump(mode="json"),
            }
            for event in events
        ]

        stmt = insert(state_transitions_table).values(rows)

        with self.engine.begin() as conn:
            conn.execute(stmt)

    def load_events(self, run_id: uuid.UUID) -> list[dict]:
        stmt = (
            select(state_transitions_table)
            .where(state_transitions_table.c.run_id == run_id)
            .order_by(
                state_transitions_table.c.propose,
                state_transitions_table.c.id,
            )
        )

        with self.engine.connect() as conn:
            rows = conn.execute(stmt).mappings().all()

        return list(rows)

    def save_snapshot(self, run_id: uuid.UUID, step: int, state: dict) -> None:
        # logger.debug("Saving snapshot of state %s", state)
        stmt = (
            insert(state_snapshots_table)
            .values(
                run_id=run_id,
                step=step,
                state=state,
            )
            .on_conflict_do_update(
                index_elements=[state_snapshots_table.c.run_id],
                set_={
                    "step": step,
                    "state": state,
                },
            )
        )

        with self.engine.begin() as conn:
            conn.execute(stmt)

    def load_latest_snapshot(self, run_id: uuid.UUID) -> Optional[Tuple[int, dict]]:
        stmt = select(
            state_snapshots_table.c.propose,
            state_snapshots_table.c.state,
        ).where(state_snapshots_table.c.run_id == run_id)

        with self.engine.connect() as conn:
            row = conn.execute(stmt).first()

        if row is None:
            return None

        return row.step, row.state
