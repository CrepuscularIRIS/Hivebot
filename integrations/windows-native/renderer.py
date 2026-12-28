"""Reuse the Local 4 renderer on DS-Bot's own 0.4.15 Host, without a Linux bridge."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'rakazo'))
from build import REV, change, patch_client


def apply(source):
    client = source/'ds-bot/src/client'
    patch_client(client)
    change(client/'sidebar.js',
           ("globalThis.dsBotApp?.localDesk ? h('strong', null, 'Hivebot') : h(BrandName)",
            "h('strong', { 'data-hive-native': 'windows' }, 'Hivebot')"),
           ("title:'Hivebot Local 4 · DS Bot'", "title:'Hivebot Native · DS Bot 0.4.15'"))
    change(client/'local.js',
           ("""h('small',{role:'status'},l('Hive Desk is disconnected. Open Hivebot Local with Start-Hivebot.cmd on Windows.',
        'Hive Desk 未连接。Windows 请用本地包的 Start-Hivebot.cmd 启动。'))""",
            """h('small',{'data-hive-device':'win32'},l('Windows · Access follows DS Bot permissions',
        'Windows · 操控权限由 DS Bot 管理'))"""))
