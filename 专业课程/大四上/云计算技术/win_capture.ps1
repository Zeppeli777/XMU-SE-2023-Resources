# 真实屏幕截图驱动：监视标记文件，把指定 mintty 窗口捕获为 PNG
param(
  [string]$Title = "mbwin",
  [string]$OutDir = "C:\Users\86158\Desktop\cloud-compute\zip_extract\【学号】_【姓名】_云原生实验\screenshots\Windows补充验证",
  [int]$MaxSeconds = 2400
)
$mark = "$env:TEMP\mbcaps"
New-Item -ItemType Directory -Force -Path $mark | Out-Null
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$labels = @{
  'd1_engine'='01_Docker引擎就绪'; 'd2_build'='02_镜像构建amd64'; 'd3_single'='03_单容器运行'
  'd4_compose'='04_compose双容器'; 'd5_comm'='05_容器间通信与资源'
  'w1_iso'='06_WSL2隔离性视图';   'w2_app'='07_WSL2内运行应用'
  'c1_engine'='08_WSL内Docker引擎'; 'c2_run'='09_WSL内运行容器'
  'l0_timing'='12_宿主机直跑计时'
}
Add-Type @'
using System;using System.Runtime.InteropServices;
public class Win32 {
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int w, int ht, uint f);
  public static readonly IntPtr HWND_TOPMOST = new IntPtr(-1);
  public static readonly IntPtr HWND_NOTOPMOST = new IntPtr(-2);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
}
'@
Add-Type -AssemblyName System.Drawing
$deadline = (Get-Date).AddSeconds($MaxSeconds)
$log = Join-Path $OutDir "_capture_log.txt"
"driver start $(Get-Date -Format HH:mm:ss)" | Out-File $log -Append
while ((Get-Date) -lt $deadline) {
  $f = Get-ChildItem $mark -Filter *.now -ErrorAction SilentlyContinue | Sort-Object Name | Select-Object -First 1
  if ($f) {
    $key = $f.BaseName
    if ($key -eq 'STOPDRIVER') { Remove-Item $f.FullName -Force; break }
    $p = Get-Process mintty -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -like "*$Title*" } | Select-Object -First 1
    if ($p -and $p.MainWindowHandle -ne 0) {
      $h = $p.MainWindowHandle
      # 置顶以避免被其他窗口（如浏览器）遮挡；捕获后恢复
      [Win32]::SetWindowPos($h, [Win32]::HWND_TOPMOST, 0, 0, 0, 0, 0x13) | Out-Null
      [Win32]::ShowWindow($h, 9) | Out-Null
      [Win32]::SetForegroundWindow($h) | Out-Null
      Start-Sleep -Milliseconds 2500
      $r = New-Object Win32+RECT
      [Win32]::GetWindowRect($h, [ref]$r)
      $w = $r.Right - $r.Left; $ht = $r.Bottom - $r.Top
      if ($w -gt 0 -and $ht -gt 0) {
        $bmp = New-Object System.Drawing.Bitmap $w, $ht
        $g = [System.Drawing.Graphics]::FromImage($bmp)
        $g.CopyFromScreen($r.Left, $r.Top, 0, 0, $bmp.Size)
        $label = $labels[$key]; if (-not $label) { $label = $key }
        $path = Join-Path $OutDir "$label.png"
        $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
        $g.Dispose(); $bmp.Dispose()
        "captured $key -> $label.png (${w}x${ht})" | Tee-Object -FilePath $log -Append
      } else { "bad rect for $key" | Out-File $log -Append }
      [Win32]::SetWindowPos($h, [Win32]::HWND_NOTOPMOST, 0, 0, 0, 0, 0x13) | Out-Null
    } else { "window not found for $key" | Out-File $log -Append }
    Remove-Item $f.FullName -Force
  }
  Start-Sleep -Milliseconds 250
}
"driver exit $(Get-Date -Format HH:mm:ss)" | Out-File $log -Append
