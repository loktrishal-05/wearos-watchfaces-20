"""Render the design catalog from the shared face descriptions."""
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]


def render(faces):
    assert len(faces) == 20 and len({face['id'] for face in faces}) == 20
    sections = ['# Design catalog', 'Descriptions are generated from `src/realistic/faces_data.py`, the single source of truth. Run `python tools/build_catalog.py` after editing design descriptions.']
    for face in faces:
        sections.extend([f"## {face['id']} — {face['name']}",
                         f"![{face['name']}](../docs/images/{face['id']}.jpg)", face['tagline']])
        for key in ('time', 'date', 'info', 'touch', 'how'):
            label = 'How built' if key == 'how' else key.title()
            sections.append(f"**{label}:** {face[key]}")
        if face['credit']:
            sections.append('**Credit:** ' + face['credit'])
    return '\n\n'.join(sections) + '\n'


if __name__ == '__main__':
    data = runpy.run_path(str(ROOT / 'src/realistic/faces_data.py'))['FACES']
    (ROOT / 'documentation/DESIGN_CATALOG.md').write_text(render(data), encoding='utf-8')
    print('Generated 20 catalog entries')
