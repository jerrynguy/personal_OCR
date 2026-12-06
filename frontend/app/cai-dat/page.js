'use client';

import { useCallback, useEffect, useRef, useState } from 'react';
import {
  AlertTriangle,
  Bot,
  CheckCircle2,
  ChevronDown,
  Cpu,
  Download,
  FolderSearch,
  Gauge,
  Info,
  Loader2,
  Square,
  Trash2,
  Upload,
  XCircle,
  Zap,
} from 'lucide-react';
import { api, upload } from '@/lib/api';

/**
 * Cài đặt: gộp "Model AI" và "Kiểm tra máy" cũ. Người dùng thường chỉ cần phần trên cùng
 * (model Nhanh / Chính xác hơn); phần nâng cao (file .gguf khác, thông số máy) thu gọn.
 */
export default function CaiDatPage() {
  const [st, setSt] = useState(null);
  const [sys, setSys] = useState(null);
  const [error, setError] = useState('');
  const [path, setPath] = useState('');
  const [pct, setPct] = useState(null);
  const fileInput = useRef(null);

  const load = useCallback(async () => {
    try {
      const [l, s] = await Promise.all([api('/llm'), api('/he-thong')]);
      setSt(l);
      setSys(s);
    } catch (e) {
      setError(e.message);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);
  const busyBg = st?.dang_nap || st?.dang_tai?.dang_chay;
  useEffect(() => {
    if (!busyBg) return undefined;
    const t = setInterval(load, 1500);
    return () => clearInterval(t);
  }, [busyBg, load]);

  const run = async (fn) => {
    setError('');
    try {
      const res = await fn();
      if (res?.danh_sach) setSt(res);
    } catch (e) {
      setError(e.message);
    }
    load();
  };

  const chooseModel = (duong_dan) => run(() => api('/llm/chon', { method: 'POST', body: { duong_dan } }));
  const onUpload = (file) =>
    run(async () => {
      if (!file) return null;
      if (!file.name.toLowerCase().endsWith('.gguf')) throw new Error('Chỉ nhận file .gguf');
      setPct(0);
      try {
        const res = await upload(`/llm/tai-len?ten=${encodeURIComponent(file.name)}`, file, {
          method: 'PUT',
          raw: true,
          onProgress: setPct,
        });
        return api('/llm/chon', { method: 'POST', body: { duong_dan: res.duong_dan } });
      } finally {
        setPct(null);
      }
    });

  if (!st || !sys) return <div className="p-6 text-sm text-gray-500">{error || 'Đang tải…'}</div>;

  const hw = sys.phan_cung;
  const rec = sys.khuyen_nghi;
  const cfg = sys.llm_cau_hinh;
  const dl = st.dang_tai;
  const onGpu = cfg && cfg.variant !== 'cpu' && cfg.gpu_layers > 0;
  const others = st.danh_sach.filter((m) => !m.goi);

  return (
    <div className="mx-auto max-w-4xl space-y-4">
      <div className="flex items-baseline gap-3">
        <h1 className="text-xl font-semibold">Cài đặt</h1>
        <span className="text-sm text-gray-500">Phiên bản {sys.phien_ban}</span>
      </div>

      {sys.nguon_dien && (
        <div className="card flex gap-2 border-amber-200 bg-amber-50 p-3 text-sm text-amber-900">
          <AlertTriangle size={15} className="mt-0.5 shrink-0" />
          Máy {sys.nguon_dien} — CPU bị hạ xung, xử lý sẽ chậm hơn nhiều lần. Hãy cắm sạc và đặt Power mode = Best
          performance.
        </div>
      )}
      {sys.goi_y.map((g) => (
        <div key={g} className="card flex gap-2 border-blue-200 bg-blue-50 p-3 text-sm text-blue-900">
          <Zap size={15} className="mt-0.5 shrink-0" /> {g}
        </div>
      ))}
      {(error || st.loi) && (
        <div className="card flex gap-2 border-red-200 bg-red-50 p-3 text-sm text-red-700">
          <AlertTriangle size={15} className="mt-0.5 shrink-0" /> {error || st.loi}
        </div>
      )}

      {/* ---------------------------------------------------------------- model AI */}
      <div className="card space-y-3 p-4">
        <h2 className="flex items-center gap-2 font-semibold">
          <Bot size={18} className="text-violet-700" /> Model AI (đọc cơ quan, trích yếu, từ khóa, người ký)
        </h2>
        <div className="grid gap-3 md:grid-cols-2">
          {st.danh_muc.map((m) => {
            const loading = dl?.dang_chay && dl.goi === m.goi;
            const tooBig = st.ram_gb < m.ram_toi_thieu;
            return (
              <div
                key={m.goi}
                className={`rounded-md border p-3 ${m.dang_dung ? 'border-green-400 bg-green-50/50' : 'border-gray-200'}`}
              >
                <div className="flex items-center gap-2 font-medium">
                  {m.goi === 'nhanh' ? <Zap size={15} className="text-amber-500" /> : <Gauge size={15} className="text-violet-600" />}
                  {m.ten}
                  {m.dang_dung && <span className="badge bg-green-50 text-green-700">Đang dùng</span>}
                </div>
                <p className="mt-1 text-xs text-gray-500">
                  {m.goi === 'nhanh'
                    ? 'Mặc định. Nhanh gấp 2–3 lần, chạy được cả máy RAM ít.'
                    : 'Đọc chính xác hơn một chút nhưng chậm hơn 2–3 lần, cần máy mạnh.'}{' '}
                  {m.dung_luong_gb} GB, cần RAM từ {m.ram_toi_thieu} GB.
                </p>
                {tooBig && <p className="mt-1 text-xs text-amber-700">Máy bạn có {st.ram_gb} GB RAM — có thể chạy không nổi.</p>}
                <div className="mt-2">
                  {loading ? (
                    <div className="space-y-1">
                      <div className="flex items-center justify-between text-xs">
                        <span>
                          Đang tải… {(dl.da_tai / 1e9).toFixed(2)} / {dl.tong ? (dl.tong / 1e9).toFixed(2) : '?'} GB
                        </span>
                        <button className="text-red-700 hover:underline" onClick={() => run(() => api('/llm/tai/dung', { method: 'POST' }))}>
                          <Square size={11} className="mr-0.5 inline" /> Dừng
                        </button>
                      </div>
                      <div className="h-2 overflow-hidden rounded bg-gray-100">
                        <div className="h-full bg-blue-600" style={{ width: `${dl.tong ? (100 * dl.da_tai) / dl.tong : 3}%` }} />
                      </div>
                    </div>
                  ) : m.dang_dung ? null : m.co_file ? (
                    <button
                      className="btn btn-primary"
                      disabled={st.dang_nap}
                      onClick={() => run(() => api(`/llm/goi/${m.goi}`, { method: 'POST' }))}
                    >
                      Dùng model này
                    </button>
                  ) : (
                    <button
                      className="btn btn-light"
                      disabled={dl?.dang_chay}
                      onClick={() => run(() => api(`/llm/tai/${m.goi}`, { method: 'POST' }))}
                      title="Cần mạng. Tải xong app tự dùng model này."
                    >
                      <Download size={14} /> Tải về ({m.dung_luong_gb} GB, cần mạng)
                    </button>
                  )}
                </div>
                {dl && !dl.dang_chay && dl.goi === m.goi && dl.loi && <p className="mt-1 text-xs text-red-700">{dl.loi}</p>}
                {m.co_file && !m.dang_dung && !loading && (
                  <button
                    className="mt-2 flex items-center gap-1 text-xs text-gray-500 hover:text-red-700"
                    disabled={st.dang_nap}
                    onClick={() =>
                      confirm(`Xóa ${m.file} (${m.dung_luong_gb} GB) khỏi máy? Muốn dùng lại thì phải tải lại.`) &&
                      run(() => api(`/llm?duong_dan=${encodeURIComponent(m.duong_dan)}`, { method: 'DELETE' }))
                    }
                  >
                    <Trash2 size={12} /> Xóa khỏi máy cho đỡ tốn ổ đĩa
                  </button>
                )}
              </div>
            );
          })}
        </div>
        <div className="flex flex-wrap items-center gap-2 text-sm text-gray-600">
          {st.dang_nap ? (
            <span className="badge bg-blue-50 text-blue-700">
              <Loader2 size={12} className="mr-1 animate-spin" /> Đang nạp {st.dang_dung}…
            </span>
          ) : st.dang_chay ? (
            <span className="badge bg-green-50 text-green-700">
              <CheckCircle2 size={12} className="mr-1" /> AI đang chạy: {st.dang_dung}
            </span>
          ) : (
            <span className="badge bg-gray-100 text-gray-600">Đang dùng {st.dang_dung || '(chưa có)'} — nạp khi xử lý</span>
          )}
          <span className="text-xs">
            Muốn nhanh hơn nữa: ở mỗi hồ sơ chọn <b>Nhanh nhất</b> hoặc <b>Cơ bản</b> (AI đọc ít trường hơn).
          </span>
        </div>
      </div>

      {/* ---------------------------------------------------------------- máy */}
      <div className="card p-4">
        <h2 className="mb-3 flex items-center gap-2 font-semibold">
          <Cpu size={18} /> Máy của bạn
        </h2>
        <dl className="grid grid-cols-[170px_1fr] gap-y-1.5 text-sm">
          <dt className="text-gray-500">CPU · RAM</dt>
          <dd>
            {hw.cpu} ({hw.nhan} nhân) · {hw.ram_gb} GB RAM
          </dd>
          <dt className="text-gray-500">Card đồ họa</dt>
          <dd>
            {hw.gpu.length
              ? hw.gpu.map((g) => (
                  <div key={g.ten}>
                    {g.ten} ({g.tich_hop ? 'tích hợp' : 'rời'}
                    {g.vram_gb ? `, ${g.vram_gb} GB` : ''})
                  </div>
                ))
              : 'Không có card rời'}
          </dd>
          <dt className="text-gray-500">AI chạy bằng</dt>
          <dd>
            {cfg ? (onGpu ? 'Card đồ họa (nhanh)' : 'CPU') : <span className="text-red-600">Chưa cài bộ chạy AI</span>}
            {cfg?.ghi_chu && <div className="text-xs text-amber-700">{cfg.ghi_chu}</div>}
          </dd>
          <dt className="text-gray-500">Đọc chữ bằng</dt>
          <dd>
            {sys.ocr_thiet_bi === 'cuda' ? 'Card NVIDIA (nhanh)' : sys.ocr_thiet_bi ? 'CPU' : 'CPU / card — biết sau khi nạp'}
          </dd>
          <dt className="text-gray-500">Model đọc chữ</dt>
          <dd className="flex items-center gap-1.5">
            {Object.values(sys.model_ocr).every(Boolean) ? (
              <>
                <CheckCircle2 size={15} className="text-green-600" /> Đủ
              </>
            ) : (
              <>
                <XCircle size={15} className="text-red-600" /> Thiếu — bấm đúp cai-dat.bat
              </>
            )}
          </dd>
        </dl>
        <details className="mt-3 text-sm">
          <summary className="cursor-pointer text-gray-500">Chi tiết kỹ thuật</summary>
          <ul className="mt-2 list-disc space-y-1 pl-5 text-gray-600">
            {rec.ly_do.map((l) => (
              <li key={l}>{l}</li>
            ))}
            <li>
              llama.cpp đã cài: {sys.llama_cpp_da_cai.join(', ') || '—'}; đang dùng bản {cfg?.variant}, {cfg?.gpu_layers} lớp
              lên GPU {cfg?.extra_args.join(' ')}
            </li>
            <li>{hw.he_dieu_hanh} · AVX2 {hw.avx2 ? 'có' : 'không'} · AVX-512 {hw.avx512 ? 'có' : 'không'}</li>
            {Object.entries(sys.model_ocr).map(([k, v]) => (
              <li key={k}>
                {k}: {v ? 'có' : 'THIẾU'}
              </li>
            ))}
          </ul>
        </details>
      </div>

      {/* ---------------------------------------------------------------- nâng cao */}
      <details className="card p-4">
        <summary className="flex cursor-pointer items-center gap-1 font-semibold">
          <ChevronDown size={16} /> Nâng cao: dùng model AI khác (file .gguf)
        </summary>
        <div className="mt-3 space-y-3">
          {others.length > 0 && (
            <table className="w-full text-sm">
              <tbody>
                {others.map((m) => (
                  <tr key={m.duong_dan} className="border-t border-gray-100">
                    <td className="py-2">
                      <div className="flex items-center gap-2 font-medium">
                        {m.ten}
                        {m.dang_dung && <span className="badge bg-green-50 text-green-700">Đang dùng</span>}
                      </div>
                      <div className="truncate text-xs text-gray-400">{m.duong_dan}</div>
                    </td>
                    <td className="whitespace-nowrap px-2 text-right">{m.dung_luong_gb} GB</td>
                    <td className="whitespace-nowrap text-right">
                      {!m.dang_dung && (
                        <button className="btn btn-light" disabled={st.dang_nap} onClick={() => chooseModel(m.duong_dan)}>
                          Dùng
                        </button>
                      )}
                      {m.trong_thu_muc_app && !m.dang_dung && (
                        <button
                          className="btn btn-danger ml-1"
                          disabled={st.dang_nap}
                          onClick={() =>
                            confirm(`Xóa file ${m.ten} khỏi máy?`) &&
                            run(() => api(`/llm?duong_dan=${encodeURIComponent(m.duong_dan)}`, { method: 'DELETE' }))
                          }
                        >
                          <Trash2 size={14} />
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
          <div className="grid gap-4 md:grid-cols-2">
            <div className="space-y-2">
              <div className="flex items-center gap-2 text-sm font-medium">
                <FolderSearch size={15} /> Dùng file có sẵn trên máy
              </div>
              <p className="text-xs text-gray-500">
                Không sao chép. Trong File Explorer: giữ Shift + bấm chuột phải vào file → Copy as path, rồi dán vào đây.
              </p>
              <input className="input" placeholder="C:\...\model.gguf" value={path} onChange={(e) => setPath(e.target.value)} />
              <button className="btn btn-light" disabled={!path.trim() || st.dang_nap} onClick={() => chooseModel(path.trim())}>
                Dùng file này
              </button>
            </div>
            <div className="space-y-2">
              <div className="flex items-center gap-2 text-sm font-medium">
                <Upload size={15} /> Chép file model vào app (vd. từ USB)
              </div>
              <p className="break-all text-xs text-gray-500">Thư mục: {st.thu_muc}</p>
              <input ref={fileInput} type="file" accept=".gguf" hidden onChange={(e) => onUpload(e.target.files[0])} />
              {pct !== null ? (
                <div className="text-sm">
                  Đang chép… {Math.round(pct * 100)}%
                  <div className="mt-1 h-2 overflow-hidden rounded bg-gray-100">
                    <div className="h-full bg-blue-600" style={{ width: `${pct * 100}%` }} />
                  </div>
                </div>
              ) : (
                <button className="btn btn-light" disabled={st.dang_nap} onClick={() => fileInput.current.click()}>
                  <Upload size={14} /> Chọn file .gguf
                </button>
              )}
            </div>
          </div>
          <p className="text-xs text-gray-500">
            Khi đổi model, app nạp thử ngay; model không chạy được thì app tự quay về model cũ. Nên dùng bản Q4 (GGUF), hỗ
            trợ tiếng Việt, dung lượng không quá ~70% RAM.
          </p>
        </div>
      </details>

      <div className="card flex gap-2 p-3 text-sm text-gray-600">
        <Info size={15} className="mt-0.5 shrink-0" />
        <span>
          Cập nhật lên bản mới: đóng app rồi bấm đúp <b>cap-nhat.bat</b> trong thư mục phần mềm. Hồ sơ, dữ liệu và model được
          giữ nguyên (xem README mục “Cập nhật lên bản mới”).
        </span>
      </div>
    </div>
  );
}
