# Cài đặt "Số hóa Lưu trữ" — KHÔNG chạy file này trực tiếp: bấm đúp cai-dat.bat ở thư mục gốc.
# Chạy lại bao nhiêu lần cũng được: phần nào đã có thì bỏ qua. cap-nhat.bat gọi file này sau khi chép bản mới.
param([switch]$KhongDung)  # -KhongDung: không chờ bấm Enter ở cuối (cap-nhat.ps1 dùng)

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
$Py = Join-Path $Root 'backend\.venv\Scripts\python.exe'
$TongBuoc = 8

function Buoc($so, $ten) {
    Write-Host ''
    Write-Host "=== Bước $so/${TongBuoc}: $ten ===" -ForegroundColor Cyan
}

function Dung($msg) {
    Write-Host ''
    Write-Host "LỖI: $msg" -ForegroundColor Red
    Write-Host 'Hãy chụp màn hình cửa sổ này và gửi cho người hỗ trợ.' -ForegroundColor Red
    Read-Host 'Bấm Enter để đóng'
    exit 1
}

function Chay([string]$moTa, [scriptblock]$lenh) {
    & $lenh
    if ($LASTEXITCODE -ne 0) { Dung "$moTa (mã lỗi $LASTEXITCODE)" }
}

function Co($lenh) {
    return [bool](Get-Command $lenh -ErrorAction SilentlyContinue)
}

# Mã băm của nhiều file (để biết lần trước đã cài / dựng với đúng nội dung này chưa -> bỏ qua cho nhanh)
function MaBam([string[]]$files) {
    $s = ($files | Sort-Object | ForEach-Object { (Get-FileHash -Algorithm SHA256 -LiteralPath $_).Hash }) -join ''
    $bytes = [Text.Encoding]::UTF8.GetBytes($s)
    return [BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash($bytes)).Replace('-', '')
}

$PhienBan = if (Test-Path 'VERSION') { (Get-Content 'VERSION' -Raw).Trim() } else { '?' }
Write-Host '=============================================' -ForegroundColor Green
Write-Host "   CÀI ĐẶT SỐ HÓA LƯU TRỮ — phiên bản $PhienBan" -ForegroundColor Green
Write-Host '   Lần đầu mất khoảng 20-40 phút (cần mạng).' -ForegroundColor Green
Write-Host '   Đừng đóng cửa sổ này cho đến khi báo XONG.' -ForegroundColor Green
Write-Host '=============================================' -ForegroundColor Green

# ---------------------------------------------------------------- 1
Buoc 1 'Kiểm tra Python 3.12 và Node.js'
$coPython = $false
if (Co 'py') {
    $null = & py -3.12 -c "print(1)" 2>$null
    $coPython = ($LASTEXITCODE -eq 0)
}
$thieu = @()
if (-not $coPython) { $thieu += 'Python 3.12' }
if (-not (Co 'node')) { $thieu += 'Node.js' }
if ($thieu.Count -gt 0) {
    if (Co 'winget') {
        Write-Host "Máy chưa có: $($thieu -join ', '). Đang tự cài..." -ForegroundColor Yellow
        if ($thieu -contains 'Python 3.12') {
            winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
        }
        if ($thieu -contains 'Node.js') {
            winget install -e --id OpenJS.NodeJS.LTS --accept-source-agreements --accept-package-agreements
        }
        Write-Host ''
        Write-Host 'Đã cài xong phần mềm cần thiết.' -ForegroundColor Green
        Write-Host 'Hãy ĐÓNG cửa sổ này rồi bấm đúp LẠI cai-dat.bat để cài tiếp.' -ForegroundColor Yellow
        Read-Host 'Bấm Enter để đóng'
        exit 0
    }
    Dung "Máy chưa có $($thieu -join ', '). Cài theo hướng dẫn mục 'Nếu cai-dat.bat báo thiếu Python / Node.js' trong README rồi chạy lại."
}
Write-Host 'Đã có Python 3.12 và Node.js.'

# ---------------------------------------------------------------- 2
Buoc 2 'Tạo môi trường Python riêng cho app'
if (Test-Path $Py) {
    Write-Host 'Đã có, bỏ qua.'
} else {
    Chay 'tạo môi trường Python' { py -3.12 -m venv backend\.venv }
}

# ---------------------------------------------------------------- 3
Buoc 3 'Cài thư viện Python (lần đầu khoảng 10 phút)'
$DauThuVien = Join-Path $Root 'backend\.venv\.da_cai_thu_vien'
$bamThuVien = MaBam @('backend\requirements.txt')
if ((Test-Path $DauThuVien) -and ((Get-Content $DauThuVien -Raw).Trim() -eq $bamThuVien)) {
    Write-Host 'Danh sách thư viện không đổi, bỏ qua.'
} else {
    Chay 'cập nhật pip' { & $Py -m pip install --upgrade pip }
    Chay 'cài thư viện' { & $Py -m pip install -r backend\requirements.txt }
    Chay 'cài VietOCR' { & $Py -m pip install --no-deps vietocr==0.3.13 }
    Set-Content -Path $DauThuVien -Value $bamThuVien
}

# ---------------------------------------------------------------- 4
Buoc 4 'Tải model đọc chữ (OCR, khoảng 400 MB)'
Chay 'tải model OCR' { & $Py backend\scripts\download_models.py }

# ---------------------------------------------------------------- 5
Buoc 5 'Bộ chạy AI (llama.cpp) phù hợp với máy (tự nhận card đồ họa)'
Chay 'tải llama.cpp' { & $Py backend\scripts\download_llama_cpp.py --auto --bo-qua-da-co }

# ---------------------------------------------------------------- 6
Buoc 6 'Đọc chữ bằng card NVIDIA (máy không có card NVIDIA thì bỏ qua)'
& $Py backend\scripts\cai_gpu.py
if ($LASTEXITCODE -ne 0) { Write-Host 'Không cài được bản dùng card — app vẫn đọc chữ bằng CPU.' -ForegroundColor Yellow }

# ---------------------------------------------------------------- 7
Buoc 7 'Model AI (bản Nhanh, khoảng 2,5 GB)'
Write-Host 'Đã có thì bỏ qua. Mạng ngắt thì app tự thử lại; lỡ đóng cửa sổ: bấm đúp lại cai-dat.bat, tải TIẾP từ chỗ dở.' -ForegroundColor Yellow
Chay 'tải model AI' { & $Py backend\scripts\download_llm.py --goi nhanh }

# ---------------------------------------------------------------- 8
Buoc 8 'Dựng giao diện'
$DauGiaoDien = Join-Path $Root 'frontend\out\.da_dung'
$nguon = Get-ChildItem -Path 'frontend' -Force |
    Where-Object { $_.Name -notin @('node_modules', 'out', '.next') } |
    ForEach-Object { if ($_.PSIsContainer) { Get-ChildItem -LiteralPath $_.FullName -Recurse -File } else { $_ } } |
    ForEach-Object { $_.FullName }
$bamGiaoDien = MaBam $nguon
if ((Test-Path $DauGiaoDien) -and ((Get-Content $DauGiaoDien -Raw).Trim() -eq $bamGiaoDien)) {
    Write-Host 'Giao diện không đổi, bỏ qua.'
} else {
    Push-Location frontend
    Chay 'cài thư viện giao diện' { npm ci --no-audit --no-fund }
    Chay 'dựng giao diện' { npm run build }
    Pop-Location
    Set-Content -Path $DauGiaoDien -Value $bamGiaoDien
}

Write-Host ''
Write-Host '=============================================' -ForegroundColor Green
Write-Host "   CÀI ĐẶT XONG! (phiên bản $PhienBan)" -ForegroundColor Green
Write-Host '   Từ giờ chỉ cần bấm đúp mo-app.bat để mở app.' -ForegroundColor Green
Write-Host '=============================================' -ForegroundColor Green
if (-not $KhongDung) { Read-Host 'Bấm Enter để đóng' }
