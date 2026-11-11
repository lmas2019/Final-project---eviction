"""Disable browser and desktop automation plugins without changing other settings."""
from pathlib import Path
from datetime import datetime
import re
import tomllib

config = Path.home() / '.codex' / 'config.toml'
original = config.read_text(encoding='utf-8-sig')
updated = original
targets = ('browser@openai-bundled', 'unified-computer-use@openai-bundled', 'computer-use@openai-bundled')
for target in targets:
    pattern = re.compile(r'(?m)^\[plugins\."' + re.escape(target) + r'"\][^\r\n]*\r?\n(?P<body>(?:(?!^\[).*(?:\n|$))*)')
    match = pattern.search(updated)
    if match:
        body = match.group('body')
        body = re.sub(r'(?m)^enabled[ \t]*=[ \t]*(?:true|false)[ \t]*\r?$', 'enabled = false', body) if re.search(r'(?m)^enabled[ \t]*=', body) else 'enabled = false\n' + body
        updated = updated[:match.start('body')] + body + updated[match.end('body'):]
    else:
        updated += f'\n[plugins."{target}"]\nenabled = false\n'
parsed = tomllib.loads(updated)
for target in targets:
    assert parsed['plugins'][target]['enabled'] is False
if updated != original:
    backup = config.with_name('config.toml.before-personal-app-block-' + datetime.now().strftime('%Y%m%d-%H%M%S') + '.bak')
    backup.write_bytes(config.read_bytes())
    config.write_text(updated, encoding='utf-8')
    print(f'Backup: {backup}')
verified = tomllib.loads(config.read_text(encoding='utf-8-sig'))
for target in targets:
    assert verified['plugins'][target]['enabled'] is False
    print(f'{target}: disabled')
