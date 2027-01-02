# PrintWindow 版截图驱动：锁屏状态下也能抓 mintty 窗口内容（直接渲染窗口，不经屏幕合成）
param(
  [string]$Title = "mbwin",
  [string]$OutDir = "C:\Users\86158\Desktop\cloud-compute\zip_extract\【学号】_【姓名】_云原生实验\screenshots\Windows补充验证",
  [int]$MaxSeconds = 900
)
$mark = "$env:TEMP\mbcaps"
New-Item -ItemType Directory -Force -Path $mark | Out-Null
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$labels = @{
  'd4_compose'='04_compose双容器'; 'l0_timing'='12_宿主机直跑计时'
  'd3_single'='03_单容器运行'
}
Add-Type @'
using System;using System.Runtime.InteropServices;
public class P {
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int w, int ht, uint f);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
  public static readonly IntPtr HWND_TOPMOST = new IntPtr(-1);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
}
'@
Add-Type -AssemblyName System.Drawing
$deadline = (Get-Date).AddSeconds($MaxSeconds)
while ((Get-Date) -lt $deadline) {
  $f = Get-ChildItem $mark -Filter *.now -ErrorAction SilentlyContinue | Sort-Object Name | Select-Object -First 1
  if ($f) {
    $key = $f.BaseName
    if ($key -eq 'STOPDRIVER') { Remove-Item $f.FullName -Force; break }
    $p = Get-Process mintty -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -like "*$Title*" } | Select-Object -First 1
    if ($p -and $p.MainWindowHandle -ne 0) {
      $h = $p.MainWindowHandle
      Start-Sleep -Milliseconds 1500
      $r = New-Object P+RECT
      [P]::GetWindowRect($h, [ref]$r) | Out-Null
      $w = $r.Right - $r.Left; $ht = $r.Bottom - $r.Top
      if ($w -gt 0 -and $ht -gt 0) {
        $bmp = New-Object System.Drawing.Bitmap $w, $ht
        $g = [System.Drawing.Graphics]::FromImage($bmp)
        $hdc = $g.GetHdc()
        [P]::PrintWindow($h, $hdc, 2) | Out-Null
        $g.ReleaseHdc($hdc)
        $label = $labels[$key]; if (-not $label) { $label = $key }
        $path = Join-Path $OutDir "$label.png"
        $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
        $g.Dispose(); $bmp.Dispose()
        "captured $key -> $label.png (${w}x${ht})" | Write-Output
      }
    } else { "window not found for $key" | Write-Output }
    Remove-Item $f.FullName -Force
  }
  Start-Sleep -Milliseconds 250
}
"driver exit" | Write-Output
