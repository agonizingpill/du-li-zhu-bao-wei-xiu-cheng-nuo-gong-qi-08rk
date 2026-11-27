from sqlalchemy import CheckConstraint, Column, ForeignKey, Integer, JSON, String, Table

from core.db import metadata
from domain.screening import APPROVED, PENDING, RETURNED


bench_steps = Table('bench_steps', metadata,
    Column('code', String(64), primary_key=True),
    Column('piece', String(64), ForeignKey('pieces.code'), nullable=False),
    Column('operation', String(160), nullable=False),
    Column('minutes', Integer, nullable=False),
    Column('first_witness', String(160), nullable=True),
    Column('second_witness', String(160), nullable=True),
    # 工时放行：待复核 -> 已核准/已退回；任何工时更正都会回到待复核。
    Column('review_state', String(16), nullable=False, server_default=PENDING),
    # 每次工时更正 +1，并参与工序快照哈希；改回原数同样使旧核准与旧估算失效。
    Column('revision', Integer, nullable=False, server_default='0'),
    # 预筛证据：同类样本量、均值/标准差、正常范围、判定理由。
    Column('screening', JSON, nullable=True),
    Column('review_note', String(160), nullable=True),
    CheckConstraint('minutes between 10 and 180'),
    CheckConstraint("operation in ('镶石拆装','抛光','整形')"),
    CheckConstraint('first_witness IS NULL OR second_witness IS NULL OR first_witness <> second_witness'),
    CheckConstraint(f"review_state in ('{APPROVED}','{PENDING}','{RETURNED}')"),
)
