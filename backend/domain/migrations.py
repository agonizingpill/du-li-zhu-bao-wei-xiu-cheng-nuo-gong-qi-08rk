"""幂等结构升级：演示环境使用命名卷，旧库不会自动获得新增列。"""
from sqlalchemy import text

from domain.bench_steps_model import bench_steps

UPGRADES = {
    'bench_steps': [
        ("review_state", "ALTER TABLE bench_steps ADD COLUMN review_state VARCHAR(16) "
                         "NOT NULL DEFAULT '待复核'"),
        ("revision", "ALTER TABLE bench_steps ADD COLUMN revision INTEGER NOT NULL DEFAULT 0"),
        ("screening", "ALTER TABLE bench_steps ADD COLUMN screening JSON"),
        ("review_note", "ALTER TABLE bench_steps ADD COLUMN review_note VARCHAR(160)"),
    ],
}


def upgrade(conn):
    for table_name, columns in UPGRADES.items():
        existing = {row[1] for row in conn.execute(text(
            "SELECT table_name, column_name FROM information_schema.columns "
            "WHERE table_name = :name"), {'name': table_name})}
        for column, statement in columns:
            if column not in existing:
                conn.execute(text(statement))
