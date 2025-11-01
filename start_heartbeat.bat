@echo off
echo Starting Heartbeat Sender...
cd /d %~dp0
python heartbeat_sender.py
pause

