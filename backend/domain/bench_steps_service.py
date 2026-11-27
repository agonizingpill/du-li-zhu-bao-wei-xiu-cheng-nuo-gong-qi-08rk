from sqlalchemy import text

from core.records import get, insert, need, scan, update
from domain.bench_steps_model import bench_steps
from domain.locks import TICKET_LOCK
from domain.pieces_model import pieces
from domain.promise_tickets_model import promise_tickets
from domain.screening import APPROVED, MIN_SAMPLES, PENDING, RETURNED, reference_range, verdict_for


def _approved_peers(conn, operation, exclude_piece):
    """同类工序、班长已核准、且不属于本件的工时样本。"""
    return [row['minutes'] for row in scan(conn, bench_steps)
            if row['operation'] == operation and row['piece'] != exclude_piece
            and row['review_state'] == APPROVED]


def _screen(conn, row):
    """按本件之外的同类核准样本重算预筛判定。"""
    stats = reference_range(_approved_peers(conn, row['operation'], row['piece']))
    state, reason = verdict_for(stats, row['minutes'])
    evidence = dict(stats)
    evidence.update({'verdict': state, 'reason': reason})
    return state, evidence


def _has_active_ticket(conn, piece_code):
    return any(row['piece'] == piece_code and row['state'] == '现行'
               for row in scan(conn, promise_tickets))


def require_piece_released(conn, piece, explanation):
    """整件工时未全部放行前，禁止估工期与签票（双见证不受影响，照常登记）。"""
    held = [row for row in scan(conn, bench_steps)
            if row['piece'] == piece['code'] and row['review_state'] != APPROVED]
    if held:
        labels = '、'.join(f"{row['code']}（{row['review_state']}）" for row in held)
        need(False, f"{explanation}：{piece['code']} 尚有工序未放行 {labels}")


def add_operation(conn, user, data):
    piece = get(conn, pieces, data.piece, lock=True)
    need(data.operation in {'镶石拆装', '抛光', '整形'} and 10 <= data.minutes <= 180, '工序或工台分钟无效')
    need(not any(row['piece'] == piece['code'] and row['operation'] == data.operation
                 for row in scan(conn, bench_steps)),
         '一件饰件的同类工序只能登记一次')
    need(not _has_active_ticket(conn, piece['code']), '已签发的工艺清单不能改动')
    row = {'code': data.code, 'piece': piece['code'], 'operation': data.operation,
           'minutes': data.minutes, 'first_witness': None, 'second_witness': None,
           'revision': 0, 'review_state': PENDING, 'review_note': None}
    row['review_state'], row['screening'] = _screen(conn, row)
    return insert(conn, bench_steps, **row)


def witness_stone(conn, user, data):
    row = get(conn, bench_steps, data.task)
    piece = get(conn, pieces, row['piece'], lock=True)
    row = get(conn, bench_steps, data.task, lock=True)
    need(row['operation'] == '镶石拆装' and piece['stone_count'] > 0, '仅贵重石拆装需要双见证')
    need(piece['seal'] == data.seal, '收件封签不一致')
    actor = user['sub']
    need(actor not in {row['first_witness'], row['second_witness']}, '同一账号不能作两次见证')
    need(row['second_witness'] is None, '工序已经完成双见证')
    if row['first_witness'] is None:
        return update(conn, bench_steps, data.task, first_witness=actor)
    return update(conn, bench_steps, data.task, second_witness=actor)


def correct_minutes(conn, user, data):
    # 与签票共用同一把咨询锁：先拿到锁的一方决定结果，避免并发互相覆盖。
    conn.execute(text('SELECT pg_advisory_xact_lock(:id)'), {'id': TICKET_LOCK})
    row = get(conn, bench_steps, data.task, lock=True)
    piece = get(conn, pieces, row['piece'], lock=True)
    need(not _has_active_ticket(conn, piece['code']), '承诺票已签出，工时已锁定，不能更正')
    need(10 <= data.minutes <= 180, '工台分钟须在 10–180')
    # 旧核准与旧判定一律失效；revision +1 使旧工序快照作废，即使改回原数也不恢复。
    fresh = dict(row)
    fresh['minutes'] = data.minutes
    fresh['revision'] = row['revision'] + 1
    fresh['review_note'] = None
    fresh['review_state'], fresh['screening'] = _screen(conn, fresh)
    return update(conn, bench_steps, data.task, minutes=data.minutes,
                  revision=fresh['revision'], review_state=fresh['review_state'],
                  review_note=None, screening=fresh['screening'])


def review_step(conn, user, data):
    row = get(conn, bench_steps, data.task, lock=True)
    get(conn, pieces, row['piece'], lock=True)
    need(data.decision in (APPROVED, RETURNED), '复核结论须为已核准或已退回')
    need(row['review_state'] != APPROVED, '该工序已放行，无须重复复核')
    note = None
    if data.decision == RETURNED:
        need(data.note and len(data.note.strip()) >= 2, '退回须填写让店员重填的说明')
        note = data.note.strip()
    # 复核时仍重算一次范围证据，班长结论覆盖预筛判定。
    _, evidence = _screen(conn, row)
    evidence['lead_decision'] = data.decision
    evidence['lead'] = user['sub']
    return update(conn, bench_steps, data.task, review_state=data.decision,
                  review_note=note, screening=evidence)


def rebuild_screening(conn):
    """按当前同类核准样本重算全部工序的预筛证据，保留班长复核结论（记为 lead_decision）。"""
    for row in scan(conn, bench_steps):
        auto_state, evidence = _screen(conn, row)
        if row['review_state'] != auto_state:
            evidence['lead_decision'] = row['review_state']
        update(conn, bench_steps, row['code'], screening=evidence)


def screening_report(conn):
    steps = scan(conn, bench_steps)
    operations = []
    for operation in sorted({row['operation'] for row in steps}):
        same = [row for row in steps if row['operation'] == operation]
        shop_range = reference_range([row['minutes'] for row in same
                                      if row['review_state'] == APPROVED])
        items = []
        for row in same:
            stats = reference_range(_approved_peers(conn, operation, row['piece']))
            state, reason = verdict_for(stats, row['minutes'])
            items.append({'code': row['code'], 'piece': row['piece'], 'minutes': row['minutes'],
                          'revision': row['revision'], 'review_state': row['review_state'],
                          'review_note': row['review_note'], 'screening': row['screening'],
                          'auto_verdict': state, 'auto_reason': reason,
                          'sample_count': stats['sample_count']})
        operations.append({'operation': operation, 'shop_range': shop_range, 'steps': items})
    blocked = []
    for piece_code in sorted({row['piece'] for row in steps}):
        pending = [row['code'] for row in steps
                   if row['piece'] == piece_code and row['review_state'] != APPROVED]
        if pending:
            blocked.append({'piece': piece_code, 'pending': pending})
    return {'min_samples': MIN_SAMPLES, 'operations': operations, 'blocked_pieces': blocked}
