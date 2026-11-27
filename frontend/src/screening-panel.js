import {request} from './api.js';
import {el} from './dom.js';

const STATE_LABEL = {'已核准': '已放行', '待复核': '待复核', '已退回': '已退回'};

function rangeText(stats) {
  if (stats.lower === undefined) return `样本 ${stats.sample_count}/${stats.min_samples}，不足`;
  return `${stats.lower}–${stats.upper} 分钟（n=${stats.sample_count}，均值 ${stats.mean}，σ ${stats.sd}）`;
}

function stateBadge(state, note) {
  return el('span', {class: 'badge ' + state}, STATE_LABEL[state] || state,
    note ? el('em', {}, note) : null);
}

export async function screeningPanel(root) {
  root.querySelectorAll('.screening-panel').forEach(node => node.remove());
  const report = await request('/bench_steps/screening');
  const panel = el('section', {class: 'screening-panel', 'aria-label': '工时预筛台账'},
    el('h2', {}, '同类工序工时预筛'),
    el('p', {class: 'panel-note'},
      `用班长已核准的同类工序估正常范围（均值 ±2σ，至少 ${report.min_samples} 条样本，自动排除本件）；超范围或样本太少转班长复核，退回件等店员重填。`),
    report.blocked_pieces.length ? el('p', {class: 'hold-banner'},
      '整件暂缓：' + report.blocked_pieces.map(x => x.piece + '（' + x.pending.join('、') + '）').join('；')) : null);
  for (const group of report.operations) {
    panel.append(
      el('div', {class: 'screen-group'},
        el('h3', {}, group.operation, el('small', {}, '门店已核准范围：' + rangeText(group.shop_range))),
        el('div', {class: 'scroll'}, el('table', {},
          el('thead', {}, el('tr', {},
            ['工序', '饰件', '分钟', '更正', '可用样本', '预筛结论', '放行状态'].map(x => el('th', {scope: 'col'}, x)))),
          el('tbody', {}, group.steps.map(step => el('tr', {},
            el('td', {}, step.code),
            el('td', {}, step.piece),
            el('td', {}, String(step.minutes)),
            el('td', {}, '第 ' + step.revision + ' 版'),
            el('td', {}, String(step.sample_count)),
            el('td', {}, step.auto_reason),
            el('td', {}, stateBadge(step.review_state, step.review_note)))))))));
  }
  root.querySelector('.title').after(panel);
}
