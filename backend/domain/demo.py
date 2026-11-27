from domain.pieces_model import pieces
from domain.bench_steps_model import bench_steps
from domain.lead_windows_model import lead_windows
from domain.promise_tickets_model import promise_tickets

# review_state/review_note 为班长复核结论；screening 证据在 seed 后由真实预筛逻辑重算，
# 以保证样本数、均值与范围和接口实时结果一致。
FIXTURES = [
    (pieces, [{'code': 'JW-001',
  'description': '椭圆戒面 · 爪位松动',
  'mass_g': 5.6,
  'stone_count': 1,
  'seal': 'BAG-892A',
  'arrived': '2026-11-24'},
 {'code': 'JW-002',
  'description': '素银细镯 · 单面划痕',
  'mass_g': 9.2,
  'stone_count': 0,
  'seal': 'BAG-893B',
  'arrived': '2026-11-24'},
 {'code': 'JW-003',
  'description': '铂金对戒 · 内圈磨痕',
  'mass_g': 6.8,
  'stone_count': 0,
  'seal': 'BAG-904C',
  'arrived': '2026-11-25'},
 {'code': 'JW-004',
  'description': 'K 金吊坠 · 扣头变形',
  'mass_g': 3.4,
  'stone_count': 0,
  'seal': 'BAG-905D',
  'arrived': '2026-11-25'},
 {'code': 'JW-005',
  'description': '银质发簪 · 通体氧化',
  'mass_g': 12.5,
  'stone_count': 0,
  'seal': 'BAG-906E',
  'arrived': '2026-11-26'},
 {'code': 'JW-006',
  'description': '黄铜袖扣 · 表面发乌',
  'mass_g': 8.1,
  'stone_count': 0,
  'seal': 'BAG-907F',
  'arrived': '2026-11-26'}]),
    (bench_steps, [
 # 贵重石拆装：全店同类核准样本不足，自动转班长复核，尚待放行（JW-001 因此暂缓）。
 {'code': 'OP-001', 'piece': 'JW-001', 'operation': '镶石拆装', 'minutes': 85,
  'first_witness': None, 'second_witness': None,
  'revision': 0, 'review_state': '待复核', 'review_note': None, 'screening': None},
 # 抛光：3 条同类核准同伴，分钟落入范围，自动放行。
 {'code': 'OP-002', 'piece': 'JW-001', 'operation': '抛光', 'minutes': 40,
  'first_witness': None, 'second_witness': None,
  'revision': 0, 'review_state': '已核准', 'review_note': None, 'screening': None},
 {'code': 'OP-003', 'piece': 'JW-002', 'operation': '抛光', 'minutes': 42,
  'first_witness': None, 'second_witness': None,
  'revision': 0, 'review_state': '已核准', 'review_note': None, 'screening': None},
 # 镶石拆装：无同类样本，班长手动核准（覆盖样本不足的预筛）。
 {'code': 'OP-004', 'piece': 'JW-003', 'operation': '镶石拆装', 'minutes': 70,
  'first_witness': None, 'second_witness': None,
  'revision': 0, 'review_state': '已核准', 'review_note': None, 'screening': None},
 # 抛光：班长对超范围值手动核准（预筛为待复核，lead_decision 覆盖）。
 {'code': 'OP-005', 'piece': 'JW-004', 'operation': '抛光', 'minutes': 62,
  'first_witness': None, 'second_witness': None,
  'revision': 0, 'review_state': '已核准', 'review_note': '手工抛光面多，班长确认 62 分钟合理', 'screening': None},
 # 抛光：90 分钟明显超范围，班长退回等店员重填（JW-005 因此暂缓）。
 {'code': 'OP-006', 'piece': 'JW-005', 'operation': '抛光', 'minutes': 90,
  'first_witness': None, 'second_witness': None,
  'revision': 0, 'review_state': '已退回',
  'review_note': '90 分钟远超同类抛光范围，请核对是否误填整形工时后重填', 'screening': None},
 # 第四条自动放行的抛光，保证每条抛光都有 3 条已核准同伴可估范围。
 {'code': 'OP-007', 'piece': 'JW-006', 'operation': '抛光', 'minutes': 44,
  'first_witness': None, 'second_witness': None,
  'revision': 0, 'review_state': '已核准', 'review_note': None, 'screening': None}]),
    (lead_windows, []),
    (promise_tickets, []),
]
