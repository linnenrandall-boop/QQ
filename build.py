"""将工程生成一个可直接打开的 HTML。仅用 Python 标准库。"""
import argparse
import base64
import json
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist' / '北京新房项目地图V1版.html'
MODULES = ['core', 'boundaries', 'metro', 'rail-panel', 'map', 'labels', 'interface']


def read(path):
    return (ROOT / path).read_text(encoding='utf-8-sig')


def check(ok, message):
    if not ok:
        raise ValueError(message)


def encode(obj):
    text = json.dumps(obj, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    return text.replace('</', '<\\/')


def coord(point):
    return (isinstance(point, list) and len(point) == 2
            and all(type(x) in (float, int) and math.isfinite(x) for x in point)
            and -180 <= point[0] <= 180 and -90 <= point[1] <= 90)


def data():
    projects = json.loads(read('data/projects.json'))
    rail = json.loads(read('data/rails.json'))
    edges = json.loads(read('data/boundaries.json'))
    thumbs = []
    check(len(edges) == 2, '边界需要市界和区界两组数据')
    for group in edges:
        for path in group:
            check(len(path) >= 2 and all(map(coord, path)), '边界坐标有误')
    for i, p in enumerate(projects, 1):
        check(i == p['i'], f'项目编号与顺序不符，预期 {i}')
        check(p['name'] and coord(p['center']), f'项目 {i} 名称或中心点有误')
        for ring in p['rings']:
            check(len(ring) >= 3 and all(map(coord, ring)), f'项目 {i} 轮廓有误')
        img = (ROOT / 'assets/thumbs' / f'{i:03d}.webp').read_bytes()
        check(img[:4] == b'RIFF' and img[8:12] == b'WEBP', f'缩略图 {i} 格式有误')
        thumbs.append(base64.b64encode(img).decode())
    stations = set()
    for line in rail:
        check(line['k'] in (0, 1, 2) and re.fullmatch('#[0-9a-fA-F]{6}', line['c']),
              line['n'] + ' 的状态或颜色有误')
        check(line['s'] and line['g'], line['n'] + ' 缺少站点或线路')
        for name, x, y in line['s']:
            check(name and coord([x, y]), line['n'] + ' 的站点有误')
            stations.add(name)
        for path in line['g']:
            check(len(path) >= 2 and all(map(coord, path)), line['n'] + ' 的线路坐标有误')
    background = (ROOT / 'assets/citylow.jpg').read_bytes()
    check(background[:2] == b'\xff\xd8', '离线底图需要使用 JPEG')
    print(f'{len(projects)} 条项目和地块记录，{len(thumbs)} 张缩略图，'
          f'{len(rail)} 条线路及区段，{len(stations)} 个去重站名')
    return {'DATA': encode(projects), 'RAIL': encode(rail), 'GOLD': encode(edges),
            'THUMB': encode(thumbs), 'LOW': base64.b64encode(background).decode()}


def render():
    values = data()
    js = ''.join(read(f'src/{part}.js') for part in MODULES)
    for key in values:
        check(js.count('@@' + key + '@@') == 1, '数据占位符异常 ' + key)
    # 保留 V1 四行内嵌资源的原始行尾，使未修改工程可逐字节重建。
    js = ''.join(s.replace('\n', '\r\n') if '@@' in s else s
                 for s in js.splitlines(keepends=True))
    js = re.sub(r'/\*@@(DATA|GOLD|RAIL|THUMB)@@\*/null|@@(LOW)@@',
                lambda m: values[m[1] or m[2]], js)
    template = read('src/index.template.html')
    check(template.count('@@STYLE@@') == template.count('@@SCRIPT@@') == 1, 'HTML 模板缺少注入位置')
    return template.replace('@@STYLE@@', read('src/styles.css')).replace('@@SCRIPT@@', js).encode('utf8')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--check', action='store_true', help='只比对现有成品，不写入文件')
    args = ap.parse_args()
    content = render()
    if args.check:
        check(DIST.read_bytes() == content, '成品与源码不一致，请确认修改后重新构建')
        print('比对通过，源码生成结果与 dist 下的地图逐字节一致。')
    else:
        DIST.parent.mkdir(exist_ok=True)
        tmp = DIST.with_suffix('.html.tmp')
        tmp.write_bytes(content)
        tmp.replace(DIST)
        print('地图已生成', DIST)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError) as exc:
        sys.exit('构建未完成，' + str(exc))

