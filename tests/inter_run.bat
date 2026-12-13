@echo off
chcp 65001 > nul
python ../src/interpretator.py test2.bin damp.xml 10-25
pause