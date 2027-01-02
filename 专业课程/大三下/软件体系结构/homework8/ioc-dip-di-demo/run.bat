@echo off
chcp 65001 > nul
set JAVA_TOOL_OPTIONS=-Dfile.encoding=UTF-8 -Dsun.stdout.encoding=UTF-8 -Dsun.stderr.encoding=UTF-8
if "%1"=="test" (
    mvn clean test
) else (
    mvn clean spring-boot:run
)
