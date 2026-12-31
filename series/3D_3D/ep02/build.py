"""Tập 2: dữ liệu cho phần chung loi_ke.py. Bảng góc trái là số tiền trong lợn đất (nghìn đồng)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import loi_ke
from lines import SCRIPT, THUMB

NGHI = {'quaylai': .9, 'me2': .8, 'guong2': .7, 'thu5': .7, 'na3': .9, 'mat4': .7, 'khang4': .8, 'qua4': .7, 'ban': .8, 'ban3': .9, 'ban4': 1.4,
        'xe4': 1.0, 'toi3': .8, 'toi4': .9, 'toi6': .9, 'lai5b': .9, 'lai7': 1.0, 'lai12': 1.0, 'lai13': 1.2, 'khang7': .8, 'sau4': .9,
        'lat4': .9, 'lat5': 1.6, 'lat8': 1.2, 'lat11b': 1.2, 'hetb': 2.4}
TIEN = [('mo2', .6, 20), ('tem2', .3, 15), ('tem3', .5, 215), ('truyen', .5, 200), ('truyen2', .3, 500), ('am', .4, 400), ('am', .85, 1000),
        ('dongho3', .15, 600), ('dongho3', .5, 2100), ('dai3', .4, 2900), ('ban', .7, 3000), ('lai6', .5, 0)]
globals().update(loi_ke.tao('ep02', SCRIPT, NGHI, 'LỢN ĐẤT', 'mo2', TIEN, [('ban3', 'toi7'), ('lai4', 'lai13'), ('lat', 'hetb')]))
