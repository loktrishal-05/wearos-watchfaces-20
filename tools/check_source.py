"""Parse Python and import only helpers known not to render, package or publish."""
import ast
import importlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    paths = sorted(path for folder in ('src', 'apps', 'tools') for path in (ROOT/folder).rglob('*.py')
                   if not any(part in {'build', '__pycache__', 'node_modules'} for part in path.parts))
    for path in paths:
        ast.parse(path.read_text(encoding='utf-8'), filename=str(path))
    print(f'PASS: parsed {len(paths)} Python files')
    for folder in ('src/engine', 'src/faces', 'src/realistic', 'src/realistic/vrm_render', 'src/experiments', 'tools'):
        sys.path.insert(0, str(ROOT/folder))
    failed = []
    for name in ('wfpack', 'fx', 'toon', 'nfaces', 'touch_fx', 'touch_fx2', 'kit', 'photo3d', 'mockup', 'faces_data', 'export_psd', 'export_svg', 'room_scene', 'galaxy', 'grab', 'grab2', 'make_package', 'r10_thundersky', 'r10_test', 'gen_scenes13', 'build_catalog', 'check_links'):
        try:
            module = importlib.import_module(name)
            if name == 'wfpack':
                assert Path(module.ROOT) == ROOT
            elif name == 'kit':
                assert Path(module.OUT_APK) == ROOT/'build/apks'
                assert Path(module.OUT_EXP) == ROOT/'build/export'
                assert module.canvas().size == (450, 450)
            elif name == 'photo3d':
                assert Path(module.ASSETS).resolve() == ROOT/'assets'
            elif name == 'faces_data':
                assert len(module.FACES) == 20
            elif name == 'build_catalog':
                faces = importlib.import_module('faces_data').FACES
                assert module.render(faces) == (ROOT/'documentation/DESIGN_CATALOG.md').read_text(encoding='utf-8')
            elif name == 'check_links':
                module.self_check()
            print('PASS import:', name)
        except ImportError as error:
            failed.append(name)
            print('UNVERIFIED import:', name, '-', error)
    print('Not imported: executable generators/builders and experiments (render/package/publish side effects).')
    return bool(failed)


if __name__ == '__main__':
    sys.exit(main())
