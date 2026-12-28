@echo off
cd /d "%~dp0"
title Bang dieu khien - dong cua so nay de dung cap nhat
python -X utf8 series\tay_du_ky\tools\dashboard.py --open --watch
pause
