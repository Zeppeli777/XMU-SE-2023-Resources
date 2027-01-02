# PowerShell 启动脚本 —— 自动设置 UTF-8 编码后运行项目
# 用法: .\run.ps1  或  .\run.ps1 test (仅跑测试)

$OutputEncoding = [System.Text.Encoding]::UTF8
[System.Console]::OutputEncoding = [System.Text.Encoding]::UTF8
[System.Console]::InputEncoding = [System.Text.Encoding]::UTF8

$env:JAVA_TOOL_OPTIONS = "-Dfile.encoding=UTF-8 -Dsun.stdout.encoding=UTF-8 -Dsun.stderr.encoding=UTF-8"

chcp 65001 | Out-Null

if ($args[0] -eq "test") {
    mvn clean test
} else {
    mvn clean spring-boot:run
}
