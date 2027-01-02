$mintty = "C:\Program Files\Git\usr\bin\mintty.exe"
& $mintty -T mbwin-docker -s 150,48 /usr/bin/bash -lc "bash /c/Users/86158/Desktop/cloud-compute/win_docker_demo.sh"
Write-Output "mintty launched"
