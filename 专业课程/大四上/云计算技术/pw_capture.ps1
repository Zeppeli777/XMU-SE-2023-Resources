param([string]$Title = "mbwin-test", [string]$Out = "$env:TEMP\pw_test.png")
Add-Type @'
using System;using System.Runtime.InteropServices;
public class P {
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int w, int ht, uint f);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
  public static readonly IntPtr HWND_TOPMOST = new IntPtr(-1);
  public static readonly IntPtr HWND_NOTOPMOST = new IntPtr(-2);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
}
'@
Add-Type -AssemblyName System.Drawing
$p = Get-Process mintty -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -like "*$Title*" } | Select-Object -First 1
if (-not $p) { Write-Output "no window"; exit 1 }
$h = $p.MainWindowHandle
Start-Sleep -Seconds 2
$r = New-Object P+RECT
[P]::GetWindowRect($h, [ref]$r) | Out-Null
$w = $r.Right - $r.Left; $ht = $r.Bottom - $r.Top
$bmp = New-Object System.Drawing.Bitmap $w, $ht
$g = [System.Drawing.Graphics]::FromImage($bmp)
$hdc = $g.GetHdc()
# PW_RENDERFULLCONTENT = 2
[P]::PrintWindow($h, $hdc, 2) | Out-Null
$g.ReleaseHdc($hdc)
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
# 检查是否全黑
$check = New-Object System.Drawing.Bitmap $Out
$mean = 0.0
for ($x = 0; $x -lt $check.Width; $x += 20) {
  for ($y = 0; $y -lt $check.Height; $y += 20) {
    $c = $check.GetPixel($x, $y); $mean += ($c.R + $c.G + $c.B) / 3
  }
}
$mean = $mean / (($check.Width / 20) * ($check.Height / 20))
$check.Dispose()
Write-Output "saved $Out (${w}x${ht}) 平均亮度: $([math]::Round($mean,1))"
