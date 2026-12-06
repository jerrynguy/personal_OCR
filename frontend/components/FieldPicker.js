'use client';

import { useState } from 'react';
import { Bot, Check, ChevronDown, Zap } from 'lucide-react';

/** Gói đang khớp với danh sách trường (hoặc 'tu_chon'). */
export function goiOf(info, value) {
  const set = new Set(value || []);
  const g = info?.goi.find((x) => x.truong.length === set.size && x.truong.every((t) => set.has(t)));
  return g ? g.id : 'tu_chon';
}

/** Tên ngắn của lựa chọn hiện tại, vd. "Cơ bản" hoặc "Tự chọn: 4 trường". */
export function goiLabel(info, value) {
  const id = goiOf(info, value);
  if (id !== 'tu_chon') return info.goi.find((g) => g.id === id).ten;
  return `Tự chọn: ${(value || []).length} trường`;
}

/**
 * Chọn những trường cần lấy từ nội dung văn bản. Ít trường cần AI -> nhanh hơn; không trường nào cần AI ->
 * không chạy AI. Trường không chọn để trống trong file Excel (file vẫn đủ 23 cột).
 */
export default function FieldPicker({ info, value, onChange, disabled = false }) {
  const current = goiOf(info, value);
  const [custom, setCustom] = useState(current === 'tu_chon');
  if (!info) return null;
  const set = new Set(value || []);
  const toggle = (id) => {
    const next = info.truong.map((t) => t.id).filter((t) => (t === id ? !set.has(t) : set.has(t)));
    if (next.length) onChange(next);
  };
  const aiCount = info.truong.filter((t) => t.can_ai && set.has(t.id)).length;

  return (
    <div className="space-y-2">
      <div className="grid gap-2 sm:grid-cols-3">
        {info.goi.map((g) => {
          const on = current === g.id;
          return (
            <button
              key={g.id}
              type="button"
              disabled={disabled}
              onClick={() => onChange(g.truong)}
              className={`flex flex-col justify-start rounded-md border p-2.5 text-left text-sm transition ${
                on ? 'border-blue-500 bg-blue-50 ring-1 ring-blue-500' : 'border-gray-200 hover:border-gray-300'
              }`}
            >
              <div className="flex items-center gap-1.5 font-medium">
                {g.id === 'nhanh_nhat' ? <Zap size={14} className="text-amber-500" /> : <Bot size={14} className="text-violet-600" />}
                {g.ten}
                {on && <Check size={14} className="ml-auto text-blue-600" />}
              </div>
              <div className="mt-0.5 text-xs leading-snug text-gray-500">{g.mo_ta}</div>
            </button>
          );
        })}
      </div>
      <button
        type="button"
        className="flex items-center gap-1 text-xs text-blue-700"
        onClick={() => setCustom(!custom)}
      >
        <ChevronDown size={13} className={custom ? 'rotate-180' : ''} /> Tự chọn từng trường
        {current === 'tu_chon' && <span className="text-gray-500">({value.length} trường)</span>}
      </button>
      {custom && (
        <div className="grid gap-1.5 rounded-md border border-gray-200 p-2.5 sm:grid-cols-2">
          {info.truong.map((t) => (
            <label key={t.id} className="flex items-center gap-2 text-sm">
              <input type="checkbox" checked={set.has(t.id)} disabled={disabled} onChange={() => toggle(t.id)} />
              {t.ten}
              {t.can_ai && <span className="badge bg-violet-50 text-violet-700">AI</span>}
            </label>
          ))}
        </div>
      )}
      <p className="text-xs text-gray-500">
        {aiCount === 0
          ? 'Không dùng AI — rất nhanh.'
          : `AI đọc ${aiCount} nhóm trường — càng ít càng nhanh.`}{' '}
        Trường không chọn sẽ để trống trong file Excel (vẫn đủ 23 cột).
      </p>
    </div>
  );
}
