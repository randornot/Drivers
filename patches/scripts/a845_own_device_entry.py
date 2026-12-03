"""Give Adreno 845 its own device entry instead of reusing the A840 one.

A845 KGSL reports 12 MB of GMEM, while the A840 entry it used to share declares
18 MB. Run after apply_a8xx_gpus.py, which registers the A845 chip id on the
A840 entry.
"""
from pathlib import Path

DEVICES = 'src/freedreno/common/freedreno_devices.py'

text = Path(DEVICES).read_text()

marker = 'name="Adreno (TM) 840"'
idx = text.find(marker)
if idx == -1:
    raise SystemExit(f'{DEVICES}: A840 entry not found')

start = text.rfind('add_gpus([', 0, idx)
end = text.find('))', idx)
if start == -1 or end == -1:
    raise SystemExit(f'{DEVICES}: A840 entry bounds not found')
end += 2

block = text[start:end]
if 'chip_id=0x44041430' not in block:
    raise SystemExit(f'{DEVICES}: A845 chip id is not on the A840 entry (run apply_a8xx_gpus.py first)')

# A840 keeps only its own chip id.
block_840 = '\n'.join(
    line for line in block.splitlines() if 'chip_id=0x44041430' not in line
)

# A845 gets a copy of the entry, with its own chip id and the GMEM size KGSL reports.
a845 = block.replace('name="Adreno (TM) 840"', 'name="Adreno (TM) 845"')
a845 = '\n'.join(
    line for line in a845.splitlines() if 'chip_id=0xffff44050A31' not in line
)
if 'gmem_size = 18 * 1024 * 1024,' not in a845:
    raise SystemExit(f'{DEVICES}: A840 gmem_size line not found in the entry')
a845 = a845.replace('gmem_size = 18 * 1024 * 1024,', 'gmem_size = 12 * 1024 * 1024,')

text = text[:start] + block_840.rstrip() + '\n\n' + a845 + text[end:]
Path(DEVICES).write_text(text)
print(f'{DEVICES}: A845 has its own entry (gmem_size 12 MB)')
