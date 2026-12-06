'use client';

import { useState } from 'react';
import { Bot, Check, ChevronDown, Zap } from 'lucide-react';

const docIds = (info) => info.truong.map((t) => t.id);
const otherIds = (info) => (info.cot_khac || []).map((c) => c.id);

/** Phần "đọc từ văn bản" (7 cột chính) của danh sách đã chọn. */
function docPart(info, value) {
  const set = new Set(value || []);
  return docIds(info).filter((t) => set.has(t));
}

/** Phần "cột khác" (16 cột, mặc định tick sẵn) của danh sách đã chọn. */
function otherPart(info, value) {
  const set = new Set(value || []);
  return otherIds(info).filter((c) => set.has(c));
}

/**
 * Lựa chọn ban đầu khi tạo hồ sơ: lấy theo lần trước (nếu có), cột khác mặc định tick hết.
 * (Lần trước chưa có cột khác nào — bản cũ chưa cho chọn cột khác — thì tick hết.)
 */
export function initialTruong(info, last) {
  const docs = docPart(info, last);
  const others = otherPart(info, last);
  return [...(docs.length ? docs : docIds(info)), ...(others.length ? others : otherIds(info))];
}

/** Gói đang khớp với phần đọc từ văn bản (hoặc 'tu_chon'). */
export function goiOf(info, value) {
  const set = new Set(docPart(info, value));
  const g = info?.goi.find((x) => x.truong.length === set.size && x.truong.every((t) => set.has(t)));
  return g ? g.id : 'tu_chon';
}

/** Tên ngắn của lựa chọn hiện tại, vd. "Cơ bản", "Tự chọn: 4 trường · bỏ 2 cột khác". */
export function goiLabel(info, value) {
  const id = goiOf(info, value);
  const base = id !== 'tu_chon' ? info.goi.find((g) => g.id === id).ten : `Tự chọn: ${docPart(info, value).length} trường`;
  const off = otherIds(info).length - otherPart(info, value).length;
  return off ? `${base} · bỏ ${off} cột khác` : base;
}

/**
 * Chọn những cột cần có trong file Excel (23 cột theo Thông tư).
 * - 7 cột ĐỌC TỪ VĂN BẢN (phần chính): ít trường cần AI -> nhanh hơn; không trường nào cần AI -> không chạy AI.
 * - 16 cột khác (thông tin hồ sơ, app tự điền, nhập tay): tick sẵn, không ảnh hưởng tốc độ.
 * Cột không chọn để trống trong file Excel (file vẫn đủ 23 cột).
 */
export default function FieldPicker({ info, value, onChange, disabled = false }) {
  const current = info ? goiOf(info, value) : 'tu_chon';
  const [custom, setCustom] = useState(current === 'tu_chon');
  const [showOther, setShowOther] = useState(false);
  if (!info) return null;
  const set = new Set(value || []);
  const docs = docPart(info, value);
  const others = otherPart(info, value);
  const allOthers = otherIds(info);
  const setParts = (d, o) => onChange([...d, ...o]);
  const toggleDoc = (id) => {
    const next = docIds(info).filter((t) => (t === id ? !set.has(t) : set.has(t)));
    if (next.length) setParts(next, others);
  };
  const toggleOther = (id) => setParts(docs, allOthers.filter((c) => (c === id ? !set.has(c) : set.has(c))));
  const aiCount = info.truong.filter((t) => t.can_ai && set.has(t.id)).length;
  const groups = [];
  (info.cot_khac || []).forEach((c) => {
    let g = groups.find((x) => x.nhom === c.nhom);
    if (!g) groups.push((g = { nhom: c.nhom, cot: [] }));
    g.cot.push(c);
  });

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
              onClick={() => setParts(g.truong, others)}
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
      <button type="button" className="flex items-center gap-1 text-xs text-blue-700" onClick={() => setCustom(!custom)}>
        <ChevronDown size={13} className={custom ? 'rotate-180' : ''} /> Tự chọn từng trường
        {current === 'tu_chon' && <span className="text-gray-500">({docs.length} trường)</span>}
      </button>
      {custom && (
        <div className="grid gap-1.5 rounded-md border border-gray-200 p-2.5 sm:grid-cols-2">
          {info.truong.map((t) => (
            <label key={t.id} className="flex items-center gap-2 text-sm">
              <input type="checkbox" checked={set.has(t.id)} disabled={disabled} onChange={() => toggleDoc(t.id)} />
              {t.ten}
              {t.can_ai && <span className="badge bg-violet-50 text-violet-700">AI</span>}
            </label>
          ))}
        </div>
      )}
      {allOthers.length > 0 && (
        <>
          <button type="button" className="flex items-center gap-1 text-xs text-blue-700" onClick={() => setShowOther(!showOther)}>
            <ChevronDown size={13} className={showOther ? 'rotate-180' : ''} /> {allOthers.length} cột khác trong file Excel
            <span className="text-gray-500">
              ({others.length === allOthers.length ? 'đã chọn hết' : `chọn ${others.length}/${allOthers.length}`} — không ảnh hưởng tốc độ)
            </span>
          </button>
          {showOther && (
            <div className="space-y-2.5 rounded-md border border-gray-200 p-2.5">
              <div className="flex gap-3 text-xs">
                <button type="button" className="text-blue-700" disabled={disabled} onClick={() => setParts(docs, allOthers)}>
                  Chọn hết
                </button>
                <button type="button" className="text-blue-700" disabled={disabled} onClick={() => setParts(docs, [])}>
                  Bỏ hết
                </button>
              </div>
              {groups.map((g) => (
                <div key={g.nhom}>
                  <div className="mb-1 text-xs font-medium text-gray-500">{g.nhom}</div>
                  <div className="grid gap-1.5 sm:grid-cols-2">
                    {g.cot.map((c) => (
                      <label key={c.id} className="flex items-center gap-2 text-sm">
                        <input type="checkbox" checked={set.has(c.id)} disabled={disabled} onChange={() => toggleOther(c.id)} />
                        {c.ten}
                      </label>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          )}
        </>
      )}
      <p className="text-xs text-gray-500">
        {aiCount === 0 ? 'Không dùng AI — rất nhanh.' : `AI đọc ${aiCount} nhóm trường — càng ít càng nhanh.`} Cột không chọn sẽ để
        trống trong file Excel (vẫn đủ 23 cột).
      </p>
    </div>
  );
}
