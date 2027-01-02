Start-Process -FilePath "C:\Program Files\Git\usr\bin\mintty.exe" -ArgumentList '-T mbwin-test -s 100,20 /usr/bin/bash -lc "echo HELLO_FROM_MINTTY; uname -s; sleep 120"'
Write-Output "launched"
