Start-Process -FilePath "C:\Program Files\Git\usr\bin\mintty.exe" -ArgumentList '-T mbwin-wsl -s 150,48 /usr/bin/bash -lc "MSYS_NO_PATHCONV=1 WSL_UTF8=1 wsl.exe -d Ubuntu -- bash /mnt/c/Users/86158/Desktop/cloud-compute/wsl2_demo.sh"'
Write-Output "launched"
