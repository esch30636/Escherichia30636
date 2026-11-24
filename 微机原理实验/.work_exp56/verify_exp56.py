"""Execute unmodified TASM MZ files and verify their peripheral writes offline.

CPU: Unicorn in 16-bit real mode. Peripheral models cover only the modes used
by these reports. Waveform time is ideal input-clock time, not PC wall time.
"""
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import sys, struct, json, hashlib

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / '.work_exp56' / 'deps'))
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_INSN
from unicorn.x86_const import (UC_X86_REG_CS, UC_X86_REG_IP, UC_X86_REG_SS,
                              UC_X86_REG_SP, UC_X86_REG_EFLAGS, UC_X86_INS_OUT)


def report_source(path, start, end):
    with ZipFile(path) as z:
        root = ET.fromstring(z.read('word/document.xml'))
    ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    lines = []
    for p in root.findall('.//w:body//w:p', ns)[start:end]:
        lines.append(''.join((n.text or '') if n.tag.endswith('}t') else
                             '\t' if n.tag.endswith('}tab') else '\n'
                             for n in p.iter()
                             if n.tag.split('}')[-1] in ['t', 'tab', 'br']))
    return '\n'.join(lines) + '\n'


def execute_mz(path, stop_port=None, stop_count=0, max_instructions=1000):
    data = path.read_bytes()
    assert data[:2] == b'MZ'
    h = struct.unpack_from('<14H', data)
    last, pages, relocations, header_paras = h[1:5]
    file_size = (pages - 1) * 512 + (last or 512)
    image = bytearray(data[header_paras * 16:file_size])
    base_segment = 0x1000
    for i in range(relocations):
        off, seg = struct.unpack_from('<HH', data, h[12] + i * 4)
        ptr = seg * 16 + off
        value = struct.unpack_from('<H', image, ptr)[0]
        struct.pack_into('<H', image, ptr, (value + base_segment) & 0xffff)
    uc = Uc(UC_ARCH_X86, UC_MODE_16)
    uc.mem_map(0, 0x110000)
    uc.mem_write(base_segment * 16, bytes(image))
    uc.reg_write(UC_X86_REG_CS, base_segment + h[11])
    uc.reg_write(UC_X86_REG_IP, h[10])
    uc.reg_write(UC_X86_REG_SS, base_segment + h[7])
    uc.reg_write(UC_X86_REG_SP, h[8])
    uc.reg_write(UC_X86_REG_EFLAGS, 2)
    writes = []

    def on_out(cpu, port, size, value, _):
        assert size == 1, 'Reports use only 8-bit I/O'
        writes.append((port, value))
        if stop_port is not None:
            count = sum(p == stop_port for p, _ in writes)
            if count >= stop_count:
                cpu.emu_stop()

    uc.hook_add(UC_HOOK_INSN, on_out, None, 1, 0, UC_X86_INS_OUT)
    entry = (base_segment + h[11]) * 16 + h[10]
    uc.emu_start(entry, 0x10ffff, timeout=30_000_000, count=max_instructions)
    return writes, {'cs': uc.reg_read(UC_X86_REG_CS),
                    'ip': uc.reg_read(UC_X86_REG_IP),
                    'exe_sha256': hashlib.sha256(data).hexdigest()}


def check_exp5(directory):
    writes, cpu = execute_mz(directory / 'EXP5.exe', 0x272, 17, 40_000_000)
    expected = [(0x273, 0x80)] + [(0x272, 8 + i % 8) for i in range(17)]
    assert writes == expected, (writes, expected)
    rows = []
    for i, (_, pc) in enumerate(writes[1:]):
        a, b, c = (pc >> 0) & 1, (pc >> 1) & 1, (pc >> 2) & 1
        g1, g2a, g2b = (pc >> 3) & 1, (pc >> 4) & 1, (pc >> 5) & 1
        enabled = g1 == 1 and g2a == 0 and g2b == 0
        address = a + 2 * b + 4 * c
        outputs = [0 if enabled and j == address else 1 for j in range(8)]
        assert enabled and outputs.count(0) == 1 and address == i % 8
        rows.append({'step': i, 'pc_hex': f'{pc:02X}', 'enabled': enabled,
                     'selected_led': f'Y{address}', 'y0_to_y7': outputs})
    csv = 'step,PC_hex,selected_LED,Y0,Y1,Y2,Y3,Y4,Y5,Y6,Y7\n'
    csv += ''.join(f"{r['step']},{r['pc_hex']},{r['selected_led']}," +
                   ','.join(map(str, r['y0_to_y7'])) + '\n' for r in rows)
    (directory / '模拟端口与译码.csv').write_text(csv, encoding='utf-8')
    return {'passed': True, 'cpu': cpu, 'io_writes': writes,
            'verified_led_states': rows,
            'scope': 'Two complete 8-state scans and wraparound; original delay loops executed'}


class Counter:
    def __init__(self, n):
        assert 2 <= n <= 65536 and n % 2 == 0
        self.n = n
        self.level = 1
        self.remaining = n // 2

    def tick(self):
        self.remaining -= 1
        if self.remaining:
            return False
        self.remaining = self.n // 2
        self.level ^= 1
        return self.level == 0


def check_exp6(directory):
    writes, cpu = execute_mz(directory / 'EXP6.exe')
    expected = [(0x263, 0x36), (0x260, 0xd0), (0x260, 0x07),
                (0x263, 0x76), (0x261, 0xe8), (0x261, 0x03)]
    assert writes == expected, (writes, expected)
    controls, bytes_by_channel = {}, {0: [], 1: []}
    for port, value in writes:
        if port == 0x263:
            channel = value >> 6
            access, mode, bcd = (value >> 4) & 3, (value >> 1) & 7, value & 1
            assert channel in (0, 1) and access == 3 and mode == 3 and bcd == 0
            controls[channel] = value
        else:
            channel = port - 0x260
            assert channel in controls
            bytes_by_channel[channel].append(value)
    n0, n1 = [bytes_by_channel[i][0] | (bytes_by_channel[i][1] << 8)
              for i in (0, 1)]
    assert (n0, n1) == (2000, 1000)
    c0, c1 = Counter(n0), Counter(n1)
    transitions = []
    # Gate held high. Cascade clocks on OUT0 falling edges. Initial phase and
    # chip loading synchronisation are excluded from steady-state assertions.
    for tick in range(1, 6_100_001):
        old = c1.level
        if c0.tick():
            c1.tick()
        if c1.level != old:
            transitions.append({'input_tick': tick, 'OUT1': c1.level,
                                'time_s_at_1MHz': tick / 1_000_000})
    widths = [b['input_tick'] - a['input_tick']
              for a, b in zip(transitions, transitions[1:])]
    rises = [r['input_tick'] for r in transitions if r['OUT1'] == 1]
    periods = [b - a for a, b in zip(rises, rises[1:])]
    assert len(periods) >= 2 and set(widths) == {1_000_000}
    assert set(periods) == {2_000_000}
    csv = 'input_tick,time_s_at_1MHz,OUT1\n' + ''.join(
        f"{r['input_tick']},{r['time_s_at_1MHz']:.6f},{r['OUT1']}\n" for r in transitions)
    (directory / '模拟方波跳变.csv').write_text(csv, encoding='utf-8')
    return {'passed': True, 'cpu': cpu, 'io_writes': writes,
            'N0': n0, 'N1': n1, 'input_hz': 1_000_000,
            'mode': 3, 'gate': 1, 'cascade': 'OUT0 -> CLK1',
            'output_period_s': 2, 'high_s': 1, 'low_s': 1,
            'transitions': transitions,
            'scope': 'Actual EXE OUT instructions plus ideal even-count mode-3 peripheral model; not hardware measurement'}


if __name__ == '__main__':
    cases = [('实验五', '实验五_74HC138译码器实验报告.docx', 'EXP5', 39, 63, check_exp5),
             ('实验六', '实验六_8253方波实验报告.docx', 'EXP6', 42, 67, check_exp6)]
    for folder, report, name, start, end, check in cases:
        directory = ROOT / folder / '星研项目'
        original = report_source(ROOT / folder / report, start, end)
        actual = (directory / (name + '.ASM')).read_text(encoding='gbk')
        assert actual == original, 'Source differs from DOCX report'
        result = check(directory)
        result['report_source_exact_match'] = True
        result['source_sha256'] = hashlib.sha256((directory / (name + '.ASM')).read_bytes()).hexdigest()
        (directory / '模拟验证结果.json').write_text(
            json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
        print(name, 'PASS', 'source matches report; actual EXE executed; peripheral assertions passed')
