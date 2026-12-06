// Kiểm thử giao diện: chọn 16 cột khác (tick sẵn, bỏ tick -> lưu) và xuất file có hộp "Lưu ở đâu?".
// Hộp lưu file của trình duyệt (showSaveFilePicker) được GIẢ LẬP: ghi nhận tên gợi ý + dữ liệu ghi vào.
// Cần server_gia.py đang chạy ở cổng 8765 với data trống, và Playwright:
//     node tests/ui_luu_file.js <thư mục dữ liệu thử> [thư mục lưu ảnh chụp]
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const BASE = 'http://127.0.0.1:8765';
const TESTDATA = path.resolve(process.argv[2]);
const SHOTS = path.resolve(process.argv[3] || 'anh_kiem_thu');
fs.mkdirSync(SHOTS, { recursive: true });
let failed = 0;
const check = (cond, msg) => {
  console.log((cond ? '  OK  ' : '  SAI ') + msg);
  if (!cond) failed++;
};

async function api(method, p, body) {
  const r = await fetch(BASE + '/api' + p, {
    method,
    headers: body && !(body instanceof FormData) ? { 'Content-Type': 'application/json' } : {},
    body: body instanceof FormData ? body : body ? JSON.stringify(body) : undefined,
  });
  if (!r.ok) throw new Error(`${method} ${p}: ${r.status} ${await r.text()}`);
  return r.status === 204 ? null : r.json();
}

(async () => {
  // hồ sơ đã xử lý (đầy đủ trường)
  const { id } = await api('POST', '/ho-so', { ho_so: { ma_ho_so: 'LF.01' } });
  const fd = new FormData();
  fd.append('file', new Blob([fs.readFileSync(path.join(TESTDATA, 'ho_so_dai.pdf'))]), 'ho_so_dai.pdf');
  await api('POST', `/ho-so/${id}/pdf`, fd);
  await api('POST', `/ho-so/${id}/xu-ly`, { ranh_gioi: [1, 3, 5] });
  for (let i = 0; i < 200; i++) {
    const d = await api('GET', `/ho-so/${id}`);
    if (d.trang_thai === 'xong' && !(d.tien_do && !d.tien_do.done)) break;
    await new Promise((r) => setTimeout(r, 300));
  }

  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.addInitScript(() => {
    window.__saved = [];
    window.__pickerMode = 'ok';
    window.showSaveFilePicker = async (opts) => {
      if (window.__pickerMode === 'cancel') throw new DOMException('Người dùng bấm Hủy', 'AbortError');
      const entry = { suggested: opts.suggestedName, types: opts.types, size: 0, head: '', removed: false };
      window.__saved.push(entry);
      return {
        name: 'chon_' + opts.suggestedName,
        remove: async () => {
          entry.removed = true;
        },
        createWritable: async () =>
          new WritableStream({
            write(c) {
              if (!entry.head) entry.head = String.fromCharCode(c[0], c[1]);
              entry.size += c.byteLength;
            },
          }),
      };
    };
  });

  // ---- 16 cột khác: tick sẵn, bỏ tick 1 cột rồi lưu
  await page.goto(`${BASE}/ho-so?id=${id}&tab=thong-tin`);
  const other = page.getByRole('button', { name: /16 cột khác trong file Excel/ });
  await other.waitFor();
  check((await other.textContent()).includes('đã chọn hết'), '16 cột khác: mặc định đã chọn hết');
  await other.click();
  await page.getByText('Lấy từ thông tin hồ sơ').waitFor();
  const ngonNgu = page.getByRole('checkbox', { name: 'Ngôn ngữ', exact: true });
  check(await ngonNgu.isChecked(), 'cột Ngôn ngữ đang tick');
  await ngonNgu.uncheck();
  check((await other.textContent()).includes('chọn 15/16'), 'bỏ tick -> 15/16');
  await page.screenshot({ path: path.join(SHOTS, 'cot-khac.png') });
  await page.getByRole('button', { name: 'Lưu lựa chọn' }).click();
  await page.getByText('Áp dụng khi xuất file').waitFor();
  const d = await api('GET', `/ho-so/${id}`);
  check(!d.truong.includes('ngon_ngu') && d.truong.length === 21, `đã lưu bỏ cột Ngôn ngữ (${d.truong.length} id)`);
  await page.getByText('bỏ 1 cột khác').first().waitFor();
  check(true, 'nhãn đầu trang: "… · bỏ 1 cột khác"');

  // ---- Xuất Excel: hỏi chỗ lưu
  await page.getByRole('button', { name: 'Excel', exact: true }).click();
  await page.getByText('Đã lưu chon_LF.01.xlsx').waitFor();
  let saved = await page.evaluate(() => window.__saved);
  check(saved.length === 1 && saved[0].suggested === 'LF.01.xlsx', `hộp lưu gợi ý tên LF.01.xlsx (${saved[0]?.suggested})`);
  check(saved[0].head === 'PK' && saved[0].size > 3000, `ghi đúng file Excel vào chỗ đã chọn (${saved[0].size} byte)`);
  check(JSON.stringify(saved[0].types).includes('.xlsx'), 'hộp lưu lọc đuôi .xlsx');
  check(!(await page.getByText('Downloads').count()), 'không nhắc thư mục Downloads');

  // ---- Bấm Hủy: không lưu, không báo lỗi
  await page.evaluate(() => (window.__pickerMode = 'cancel'));
  await page.getByRole('button', { name: 'CSV', exact: true }).click();
  await page.waitForTimeout(800);
  saved = await page.evaluate(() => window.__saved);
  check(saved.length === 1, 'bấm Hủy -> không lưu gì');
  check(!(await page.locator('.bg-red-50').count()), 'bấm Hủy -> không báo lỗi');

  // ---- PDF từng tài liệu (.zip)
  await page.evaluate(() => (window.__pickerMode = 'ok'));
  await page.getByRole('button', { name: 'PDF từng tài liệu' }).click();
  await page.getByText('Đã lưu chon_LF.01_tai_lieu_pdf.zip').waitFor();
  saved = await page.evaluate(() => window.__saved);
  check(saved[1].head === 'PK' && JSON.stringify(saved[1].types).includes('.zip'), 'xuất PDF từng tài liệu: file .zip');

  // ---- Xuất gộp từ danh sách hồ sơ
  await page.goto(BASE + '/');
  await page.getByText('Excel gộp (1 file)').click();
  await page.getByText(/Đã lưu chon_nhieu_ho_so_\d{8}_\d{4}\.xlsx\./).waitFor();
  saved = await page.evaluate(() => window.__saved);
  check(saved.length === 1 && saved[0].head === 'PK', 'Excel gộp: hỏi chỗ lưu và ghi file');
  await page.screenshot({ path: path.join(SHOTS, 'da-luu.png') });

  check(!errors.length, 'lỗi console: ' + (errors.join(' | ') || 'không có'));
  await browser.close();
  console.log(failed ? `\n${failed} KIỂM TRA SAI` : '\nTẤT CẢ ĐẠT');
  process.exit(failed ? 1 : 0);
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
