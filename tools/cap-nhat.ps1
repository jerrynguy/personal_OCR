# Cập nhật "Số hóa Lưu trữ" lên bản mới — KHÔNG chạy file này trực tiếp: bấm đúp cap-nhat.bat ở thư mục gốc.
#
# Bản mới lấy từ (theo thứ tự):
#   1. file ZIP kéo thả vào cap-nhat.bat (máy không có mạng: chép ZIP bằng USB),
#   2. file personal_OCR*.zip đặt cạnh cap-nhat.bat,
#   3. tải từ GitHub (cần mạng).
# Thư mục có .git (người phát triển) -> dùng git pull.
#
# KHÔNG đụng tới: data\ (hồ sơ, CSDL), models\ (model AI, OCR), backend\.venv (thư viện Python).
# Trước khi thay: sao lưu CSDL vào data\sao-luu\. Sau khi thay: chạy cai-dat.ps1 của bản mới (chỉ cài phần thay đổi).
param([string]$Root, [string]$Zip)

$ErrorActionPreference = 'Stop'
$Url = 'https://github.com/jerrynguy/personal_OCR/archive/refs/heads/main.zip'

function Dung($msg) {
    Write-Host ''
    Write-Host "LỖI: $msg" -ForegroundColor Red
    Write-Host 'App CHƯA bị thay đổi gì (hoặc đã có bản sao lưu ở data\sao-luu). Chụp màn hình gửi người hỗ trợ.' -ForegroundColor Red
    Read-Host 'Bấm Enter để đóng'
    exit 1
}

$Root = (Resolve-Path $Root).Path
Set-Location $Root
if (-not (Test-Path (Join-Path $Root 'tools\cai-dat.ps1'))) { Dung "Không thấy thư mục app ở $Root" }
$Cu = if (Test-Path 'VERSION') { (Get-Content 'VERSION' -Raw).Trim() } else { '1.x' }

Write-Host '=============================================' -ForegroundColor Green
Write-Host '   CẬP NHẬT SỐ HÓA LƯU TRỮ' -ForegroundColor Green
Write-Host "   Bản đang dùng: $Cu" -ForegroundColor Green
Write-Host '   Hồ sơ, dữ liệu và model AI được giữ nguyên.' -ForegroundColor Green
Write-Host '=============================================' -ForegroundColor Green

# ---------------------------------------------------------------- app đang mở?
$venv = Join-Path $Root 'backend\.venv'
$dangChay = Get-Process -ErrorAction SilentlyContinue |
    Where-Object { $_.Path -and ($_.Path.StartsWith($venv, 'OrdinalIgnoreCase') -or $_.Path.StartsWith((Join-Path $Root 'models'), 'OrdinalIgnoreCase')) }
while ($dangChay) {
    Write-Host ''
    Write-Host 'App đang mở. Hãy ĐÓNG cửa sổ đen của app (mo-app.bat) trước.' -ForegroundColor Yellow
    Write-Host '(Nếu đang có hồ sơ xử lý: không sao, mở lại app sau khi cập nhật sẽ tự làm tiếp.)'
    Read-Host 'Đóng xong thì bấm Enter'
    $dangChay = Get-Process -ErrorAction SilentlyContinue |
        Where-Object { $_.Path -and ($_.Path.StartsWith($venv, 'OrdinalIgnoreCase') -or $_.Path.StartsWith((Join-Path $Root 'models'), 'OrdinalIgnoreCase')) }
}

# ---------------------------------------------------------------- sao lưu CSDL
$db = Join-Path $Root 'data\sohoa.db'
if (Test-Path $db) {
    $saoLuu = Join-Path $Root 'data\sao-luu'
    New-Item -ItemType Directory -Force -Path $saoLuu | Out-Null
    $dich = Join-Path $saoLuu ("sohoa_ban_{0}_{1}.db" -f $Cu, (Get-Date -Format 'yyyyMMdd_HHmmss'))
    Copy-Item $db $dich
    Write-Host "Đã sao lưu dữ liệu: $dich"
}

# ---------------------------------------------------------------- lấy bản mới
if (Test-Path (Join-Path $Root '.git')) {
    if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Dung 'Thư mục là bản git nhưng máy không có git' }
    Write-Host ''
    Write-Host 'Thư mục là bản git -> git pull'
    git pull --ff-only
    if ($LASTEXITCODE -ne 0) { Dung 'git pull không thành công (có sửa đổi chưa commit?)' }
} else {
    $tam = Join-Path $env:TEMP ('sohoa-cap-nhat-' + (Get-Random))
    New-Item -ItemType Directory -Force -Path $tam | Out-Null
    try {
        if (-not $Zip) {
            $canh = Get-ChildItem -Path $Root -Filter 'personal_OCR*.zip' -File -ErrorAction SilentlyContinue |
                Sort-Object LastWriteTime -Descending | Select-Object -First 1
            if ($canh) {
                $tl = Read-Host "Dùng file $($canh.Name) để cập nhật? (C = có / K = không, tải từ mạng)"
                if ($tl -notmatch '^[kK]') { $Zip = $canh.FullName }
            }
        }
        if (-not $Zip) {
            Write-Host ''
            Write-Host 'Đang tải bản mới từ GitHub...'
            $Zip = Join-Path $tam 'ban_moi.zip'
            try {
                [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
                Invoke-WebRequest -Uri $Url -OutFile $Zip -UseBasicParsing
            } catch {
                Dung "Không tải được bản mới ($($_.Exception.Message)). Kiểm tra mạng, hoặc tải ZIP ở máy khác rồi kéo thả file ZIP vào cap-nhat.bat."
            }
        }
        if (-not (Test-Path $Zip)) { Dung "Không thấy file $Zip" }
        Write-Host "Giải nén $Zip ..."
        Expand-Archive -LiteralPath $Zip -DestinationPath (Join-Path $tam 'x') -Force
        $moi = Get-ChildItem (Join-Path $tam 'x') -Recurse -Filter 'cai-dat.bat' -File | Select-Object -First 1
        if (-not $moi) { Dung 'File ZIP không phải bản của app (không có cai-dat.bat)' }
        $Nguon = $moi.DirectoryName
        $Moi = if (Test-Path (Join-Path $Nguon 'VERSION')) { (Get-Content (Join-Path $Nguon 'VERSION') -Raw).Trim() } else { '?' }
        Write-Host "Bản mới: $Moi"
        if ($Moi -eq $Cu) {
            $tl = Read-Host 'Bản mới giống bản đang dùng. Vẫn cài lại? (C/K)'
            if ($tl -notmatch '^[cC]') { exit 0 }
        }

        # Thư mục code: chép GƯƠNG (file bản mới đã bỏ thì xóa ở máy). Thư mục trong /XD không bị đụng tới.
        foreach ($d in @('backend\app', 'backend\scripts', 'backend\tests', 'frontend', 'tools', 'docs')) {
            if (-not (Test-Path (Join-Path $Nguon $d))) { continue }
            robocopy (Join-Path $Nguon $d) (Join-Path $Root $d) /MIR /NFL /NDL /NJH /NJS /NP /XD node_modules out .next __pycache__ | Out-Null
            if ($LASTEXITCODE -ge 8) { Dung "Chép thư mục $d không thành công (mã $LASTEXITCODE)" }
        }
        # File ở gốc (không đụng data\, models\, backend\.venv)
        Get-ChildItem -Path $Nguon -File | ForEach-Object { Copy-Item $_.FullName (Join-Path $Root $_.Name) -Force }
        Get-ChildItem -Path (Join-Path $Nguon 'backend') -File | ForEach-Object {
            Copy-Item $_.FullName (Join-Path $Root ('backend\' + $_.Name)) -Force
        }
    } finally {
        Remove-Item -Recurse -Force $tam -ErrorAction SilentlyContinue
    }
}

# ---------------------------------------------------------------- cài phần thay đổi (bằng bộ cài của bản mới)
Write-Host ''
Write-Host 'Đã chép bản mới. Chạy bộ cài để cài phần thay đổi (phần nào có rồi thì bỏ qua)...' -ForegroundColor Cyan
& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Root 'tools\cai-dat.ps1') -KhongDung
if ($LASTEXITCODE -ne 0) { Dung 'Bộ cài báo lỗi (xem phía trên). Bấm đúp cai-dat.bat để chạy lại phần còn thiếu.' }

$Moi = if (Test-Path 'VERSION') { (Get-Content 'VERSION' -Raw).Trim() } else { '?' }
Write-Host ''
Write-Host '=============================================' -ForegroundColor Green
Write-Host "   CẬP NHẬT XONG: $Cu -> $Moi" -ForegroundColor Green
Write-Host '   Bấm đúp mo-app.bat để mở app. Lần mở đầu app tự nâng cấp dữ liệu cũ.' -ForegroundColor Green
Write-Host '=============================================' -ForegroundColor Green
Read-Host 'Bấm Enter để đóng'
