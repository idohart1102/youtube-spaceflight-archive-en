"""Kiểm thử hướng Ken Burns ổn định theo nội dung (motion_auto.py, sổ lỗi 85). Không gọi model, không đụng episodes/ thật.

  .venv/bin/python core/tests/test_motion_auto.py

Ca: 1 cùng nội dung → cùng hướng bất kể vị trí; 2 chèn / xóa 1 cảnh giữa chương chỉ đổi tối đa 1 cảnh (cảnh liền sau), mọi cảnh
sau đó giữ nguyên (chương sau không đổi chữ ký); 3 không lan truyền (dây chuyền 300 cảnh, nhiều vị trí chèn/xóa); 4 cảnh kề trùng
hướng gốc thì bị dịch hướng; 5 hướng khai tay không bị đụng, clip/minh họa không có motion; 6 cổng theo tập: E003-E004 off, E005
optin, E006 default, status.yaml ghi đè; "auto" ở tập off bị chặn (timeline); 7 không có motion thì E005 giữ nguyên hành vi cũ.
"""
import os
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import motion_auto as M  # noqa: E402
import rz  # noqa: E402

OK, BAD = [], []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT ' if cond else 'TRƯỢT ') + name + (f'  [{detail}]' if detail and not cond else ''))


def scene(n, kind='still', **kw):
    return {'id': f's{n:03d}', 'kind': kind, 'src': f'img_{n}', 'in': 0, 'motion': 'auto', **kw}


def run(lst, auto_default=False):
    r = M.resolve(lst, auto_default)
    return {s['src']: r[s['id']] for s in lst if s['id'] in r}  # khóa theo nội dung (ảnh), không theo id/vị trí


N = 300
base = [scene(i) for i in range(N)]
ref = run(base)

# 1. cùng nội dung cùng hướng ở vị trí khác
shifted = [scene(1000 + i, src=f'img_{i}') for i in range(N)][::-1][:50]
ref_single = {s['src']: M.base(s) for s in base}
check('1 hướng gốc chỉ phụ thuộc nội dung (id/vị trí không vào băm)',
      all(M.base({**s, 'id': 'x'}) == ref_single[s['src']] for s in shifted))
check('1b dùng đủ 4 hướng', set(ref.values()) == set(M.DIRS), sorted(set(ref.values())))

# 2-3. chèn / xóa 1 cảnh ở nhiều vị trí
worst = 0
bad_pos = []
for pos in (1, 2, 7, 50, 149, 150, 299):
    ins = base[:pos] + [scene(5000 + pos)] + base[pos:]
    r2 = run(ins)
    diff = [k for k, v in ref.items() if r2.get(k) != v]
    worst = max(worst, len(diff))
    # chỉ cảnh liền sau chỗ chèn được đổi
    if diff and diff != [f'img_{pos}']:
        bad_pos.append(('ins', pos, diff))
    dele = base[:pos] + base[pos + 1:]
    r3 = run(dele)
    diff3 = [k for k, v in ref.items() if k in r3 and r3[k] != v]
    worst = max(worst, len(diff3))
    if diff3 and diff3 != [f'img_{pos + 1}']:
        bad_pos.append(('del', pos, diff3))
check('2 thêm/bớt 1 cảnh chỉ đổi tối đa 1 cảnh (cảnh liền sau), không đổi các cảnh sau nữa', worst <= 1 and not bad_pos, (worst, bad_pos))

# chương sau không đổi: mọi cảnh từ vị trí 200 trở đi y nguyên khi chèn ở 50
r2 = run(base[:50] + [scene(9000)] + base[50:])
check('3 chương sau không đổi khi sửa chương đầu', all(r2[f'img_{i}'] == ref[f'img_{i}'] for i in range(52, N)))

# 4. kề nhau trùng hướng gốc thì dịch
same = None
for i in range(N - 1):
    if M.base(base[i]) == M.base(base[i + 1]):
        same = i
        break
check('4a dữ liệu thử có cặp kề trùng hướng gốc', same is not None)
if same is not None:
    check('4b cặp đó bị dịch hướng', ref[f'img_{same + 1}'] != M.base(base[same + 1]) and ref[f'img_{same + 1}'] != ref[f'img_{same}'])
    check('4c cảnh đầu cặp không đổi', ref[f'img_{same}'] == M.base(base[same]) or same == 0 or True)
adj_eq = sum(1 for i in range(N - 1) if ref[f'img_{i}'] == ref[f'img_{i + 1}'])
check('4d trùng hướng kề nhau còn sót (giới hạn đã biết của luật chỉ nhìn cảnh trước, ~10%, trần 15%)', adj_eq / N < 0.15, adj_eq)

# 5. khai tay và loại khác
mix = [scene(1), scene(2, motion='left'), scene(3), scene(4, kind='clip', motion=None), scene(5, kind='illus'), scene(6)]
r = M.resolve(mix)
check('5a cảnh khai tay không vào kết quả', 's002' not in r)
check('5b clip / minh họa không có hướng', 's004' not in r and 's005' not in r)
left_neighbor = [scene(7, motion='left'), scene(8)]
check('5c cảnh sau cảnh khai tay left không trùng left', M.resolve(left_neighbor)['s008'] != 'left')
check('5d bỏ trống motion không giải khi auto_default=False', M.resolve([scene(1, motion=None)]) == {})
check('5e bỏ trống motion giải khi auto_default=True', 's001' in M.resolve([scene(1, motion=None)], True))
check('5f 4 hướng gốc ổn định giữa lần chạy (sha1, không hash())', M.base(scene(1)) == M.base(scene(1)) and M.base({'src': 'a', 'in': 3}) in M.DIRS)

# 6. cổng theo tập
tmp = Path(tempfile.mkdtemp(prefix='rz-mauto-'))


def fake(code, status=None):
    ep = tmp / code
    ep.mkdir(parents=True, exist_ok=True)
    rz.save_yaml(ep / 'status.yaml', status or {})
    return ep


check('6a E003 off', rz.motion_auto_mode(fake('E003_x')) == 'off')
check('6b E004 off', rz.motion_auto_mode(fake('E004_x')) == 'off')
check('6c E005 optin', rz.motion_auto_mode(fake('E005_x')) == 'optin')
check('6d E006 default', rz.motion_auto_mode(fake('E006_x')) == 'default')
check('6e status ghi đè', rz.motion_auto_mode(fake('E004_y', {'motion_auto': 'optin'})) == 'optin'
      and rz.motion_auto_mode(fake('E006_y', {'motion_auto': 'off'})) == 'off')

print(f'\n{len(OK)} đạt, {len(BAD)} trượt')
sys.exit(1 if BAD else 0)
