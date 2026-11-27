import {screeningPanel} from '../screening-panel.js';
import {workspace} from '../workspace.js';

const page = {
  "title": "金工工序与见证",
  "module": "工序与双见证",
  "caption": "工序与双见证",
  "detail": "工时先用班长核准的同类工序预筛：超范围或样本太少转班长复核，退回件等店员重填；未全部放行前整件暂缓估工期与签票，见证照常登记。",
  "path": "/bench_steps",
  "columns": [
    {"name": "code", "label": "编号"},
    {"name": "piece", "label": "饰件编号"},
    {"name": "operation", "label": "工序"},
    {"name": "minutes", "label": "工台分钟"},
    {"name": "revision", "label": "工时版本"},
    {"name": "review_state", "label": "放行状态"},
    {"name": "review_note", "label": "复核备注"},
    {"name": "first_witness", "label": "第一见证"},
    {"name": "second_witness", "label": "第二见证"}
  ],
  "layout": "flip",
  "view": "table",
  "actions": [
    {
      "name": "add_operation",
      "label": "登记下一道工序",
      "path": "/bench_steps/add-operation",
      "fields": [
        {"name": "code", "label": "工序编号", "kind": "text", "initial": "OP-011"},
        {"name": "piece", "label": "饰件编号", "kind": "text", "initial": "JW-011"},
        {"name": "operation", "label": "工序名", "kind": "text", "initial": "整形"},
        {"name": "minutes", "label": "分钟", "kind": "int", "initial": 30}
      ],
      "help": "登记后自动按同类已核准工时预筛；未放行前该饰件暂缓估工期与签票。",
      "roles": ["operator", "reviewer"],
      "success": "已写入"
    },
    {
      "name": "correct_minutes",
      "label": "更正式件工时",
      "path": "/bench_steps/correct-minutes",
      "fields": [
        {"name": "task", "label": "工序编号", "kind": "text", "initial": "OP-006"},
        {"name": "minutes", "label": "更正后分钟", "kind": "int", "initial": 45}
      ],
      "help": "更正后旧核准与旧判定立即失效并重新预筛；即使改回原数，旧估算与旧票也需重算。票签出后工时锁定。",
      "roles": ["operator", "reviewer"],
      "success": "已更正"
    },
    {
      "name": "review_step",
      "label": "班长复核工时",
      "path": "/bench_steps/review-step",
      "fields": [
        {"name": "task", "label": "工序编号", "kind": "text", "initial": "OP-001"},
        {"name": "decision", "label": "复核结论", "kind": "select",
         "options": ["已核准", "已退回"], "initial": "已核准"},
        {"name": "note", "label": "退回说明（退回时必填）", "kind": "text", "initial": ""}
      ],
      "help": "核准即放行该工序；退回须写明让店员重填的原因。",
      "roles": ["reviewer"],
      "success": "已复核"
    },
    {
      "name": "witness_stone",
      "label": "见证贵重石拆装",
      "path": "/bench_steps/witness-stone",
      "fields": [
        {"name": "task", "label": "工序编号", "kind": "text", "initial": "OP-001"},
        {"name": "seal", "label": "复见收件封签", "kind": "text", "initial": "BAG-892A"}
      ],
      "help": "工时暂缓不影响见证：签名须来自不同账号并使用同一收件封签。",
      "roles": ["operator", "reviewer"],
      "success": "已写入"
    }
  ]
};

export const {title} = page;
export const key = "bench_steps";
export async function render(root, role) {
  await workspace(root, role, page, screeningPanel);
}
