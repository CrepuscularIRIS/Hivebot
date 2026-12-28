"""Exercise the recipient kit checker without modifying the build or installed profiles."""
from pathlib import Path
from tempfile import TemporaryDirectory
import re
import runpy
import shutil
import sys

app=Path(sys.argv[1]).resolve(strict=True)
check=runpy.run_path(str(Path(__file__).resolve().parents[3]/'integrations/windows/navigation.py'))['verify']
entry=check(app)
print('PASS assembled desktop and active organization settings', entry)


def rejected(path):
    try:
        check(path)
    except (ValueError,OSError):
        return
    raise AssertionError('accepted an incomplete build')


with TemporaryDirectory() as tmp:
    root=Path(tmp)
    src=Path('resources/app')
    ui=src/'ui/dist'
    for folder in (ui/'assets',src/'src'):
        (root/folder).mkdir(parents=True)
    for name in ('launch','resources/app/node_modules'):
        (root/name).symlink_to(app/name,target_is_directory=True)
    for file in (app/src/'src').iterdir():
        if file.is_file():
            (root/src/'src'/file.name).symlink_to(file)
    for name in ['index.html',entry]:
        shutil.copy(app/ui/name,root/ui/name)
    files=re.findall(rb'\./(settings-[\w-]{8}\.js)',(app/ui/entry).read_bytes())
    settings,=set(files)
    computer,=set(re.findall(rb'\./(computer-[\w-]{8}\.js)',(app/ui/entry).read_bytes()))
    lazy,=set(re.findall(rb'\./(settings-pages-lazy-[\w-]{8}\.js)',(app/ui/entry).read_bytes()))
    chunk_index=root/ui/'assets'/lazy.decode('ascii')
    shutil.copy(app/ui/'assets'/chunk_index.name,chunk_index)
    voice,=set(re.findall(rb'\./(services-settings-[\w-]{8}\.js)',chunk_index.read_bytes()))
    speech=root/ui/'assets'/voice.decode('ascii')
    shutil.copy(app/ui/'assets'/speech.name,speech)
    desk=root/ui/'assets'/computer.decode('ascii')
    shutil.copy(app/ui/'assets'/desk.name,desk)
    chunk=root/ui/'assets'/settings.decode('ascii')
    shutil.copy(app/ui/'assets'/chunk.name,chunk)
    check(root)
    chunk.rename(chunk.with_name('settings-obsolete.js'))
    rejected(root)
    chunk.write_text('/* previous settings */')
    rejected(root)
    print('PASS missing or outdated settings rejected despite a complete stale bundle')
    shutil.copy(app/ui/'assets'/chunk.name,chunk)
    check(root)
    desk.rename(desk.with_name('computer-obsolete.js'))
    rejected(root)
    desk.write_text('/* no shortcut preference */')
    rejected(root)
    shutil.copy(app/ui/'assets'/desk.name,desk)
    check(root)
    print('PASS missing or outdated computer page rejected despite a complete stale bundle')
    speech.rename(speech.with_name('services-settings-obsolete.js'))
    rejected(root)
    speech.write_text('/* old dictation UI */')
    rejected(root)
    shutil.copy(app/ui/'assets'/speech.name,speech)
    check(root)
    print('PASS missing or stale speech page rejected')
    module=root/src/'src/team-organization.mjs'
    module.unlink()  # Temporary symlink only.
    rejected(root)
    module.write_text('export function organization() {}')
    rejected(root)
    print('PASS missing and outdated main-process organization bridges rejected')
