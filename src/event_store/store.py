import uuid
from uuid import UUID
from typing import Optional, Tuple, List

from src.config import settings

from sqlalchemy.engine import Engine
from sqlalchemy import create_engine, select

from sqlalchemy.dialects.postgresql import insert

from src.event_store.tables.runs import runs_table
from src.event_store.tables.state_snapshots import state_snapshots_table
from src.event_store.tables.state_transitions import state_transitions_table


class EventStore:
    def create_run(self, initial_state: dict) -> UUID:
        raise NotImplementedError

    def append_transition(
        self,
        run_id: UUID,
        step: int,
        agent_name: str,
        delta: dict,
    ) -> None:
        raise NotImplementedError

    def load_transitions(self, run_id: UUID) -> List[dict]:
        raise NotImplementedError

    def save_snapshot(self, run_id: UUID, step: int, state: dict) -> None:
        raise NotImplementedError

    def load_latest_snapshot(self, run_id: UUID) -> Optional[Tuple[int, dict]]:
        raise NotImplementedError


class PostgresEventStore:
    def __init__(self, engine: Engine | None = None):
        self.engine = engine or create_engine(settings.postgresql)

    # -------------------------
    # Runs
    # -------------------------

    def create_run(self, initial_state: dict) -> uuid.UUID:
        run_id = uuid.uuid4()

        stmt = insert(runs_table).values(
            id=run_id,
            initial_state=initial_state,
        )

        with self.engine.begin() as conn:
            conn.execute(stmt)

        return run_id

    # -------------------------
    # Transitions (events)
    # -------------------------

    def append_transition(
        self,
        run_id: uuid.UUID,
        step: int,
        agent_name: str,
        delta: dict,
    ) -> None:
        stmt = insert(state_transitions_table).values(
            id=uuid.uuid4(),
            run_id=run_id,
            step=step,
            agent_name=agent_name,
            delta=delta,
        )

        with self.engine.begin() as conn:
            conn.execute(stmt)

    def load_transitions(self, run_id: uuid.UUID) -> List[dict]:
        stmt = (
            select(state_transitions_table)
            .where(state_transitions_table.c.run_id == run_id)
            .order_by(state_transitions_table.c.step)
        )

        with self.engine.connect() as conn:
            rows = conn.execute(stmt).mappings().all()

        return list(rows)

    # -------------------------
    # Snapshots (cache)
    # -------------------------

    def save_snapshot(self, run_id: uuid.UUID, step: int, state: dict) -> None:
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
            state_snapshots_table.c.step,
            state_snapshots_table.c.state,
        ).where(state_snapshots_table.c.run_id == run_id)

        with self.engine.connect() as conn:
            row = conn.execute(stmt).first()

        if row is None:
            return None

        return row.step, row.state
