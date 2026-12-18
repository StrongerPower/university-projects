"""Run offline examples in temporary folders without changing the project files."""
from pathlib import Path
import shutil
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]


def run(directory, args, data='', expect=None):
    result = subprocess.run(args, cwd=directory, timeout=20, input=data,
                            text=True, check=True, capture_output=True)
    if expect is not None and expect not in result.stdout:
        raise RuntimeError(f'{args[0]}: missing output {expect!r}')


def test_examples():
    for tool in ('cc', 'c++', 'flex'):
        if not shutil.which(tool):
            raise SystemExit(f'Required tool not found: {tool}')
    with tempfile.TemporaryDirectory() as folder:
        d = Path(folder)
        for name in ('freq.txt', 'sample.txt'):
            shutil.copyfile(root / 'systems/huffman' / name, d / name)
        run(d, ['c++', '-std=c++17', str(root / 'systems/huffman/main.cpp'), '-o', 'codec'])
        run(d, ['./codec'], '1\nfreq\ntree\n2\ntree\nsample\nencoded\n3\ntree\nencoded\ndecoded\n0\n')
        if (d / 'sample.txt').read_bytes() != (d / 'decoded.txt').read_bytes():
            raise RuntimeError('Huffman round trip failed')
        print('OK  Huffman round trip')
        run(d, ['cc', '-std=c11', str(root / 'systems/sqlite-fs/main.c'), '-lsqlite3', '-o', 'fs'])
        run(d, ['./fs'], 'mkdir docs\ncd docs\ntouch journal\nexit\n')
        run(d, ['./fs'], 'tree\nexit\n', 'journal')
        print('OK  SQLite file tree after restart')
        grammar = root / 'systems/compiler-lab'
        shutil.copyfile(grammar / 'grammar2.txt', d / 'grammar2.txt')
        run(d, ['c++', '-std=c++17', str(grammar / 'parser.cpp'), '-o', 'parser'])
        run(d, ['./parser'], expect='分析成功')
        print('OK  LL(1) parser')
        run(d, ['flex', '-o', 'lexer.c', str(grammar / 'lexer.l')])
        run(d, ['cc', 'lexer.c', '-o', 'lexer'])
        run(d, ['./lexer'], 'int sample := 3;\n', 'sample')
        print('OK  Flex lexer')
        run(d, ['c++', '-std=c++17', str(root / 'labs/memory-partitions/main.cpp'), '-o', 'memory'])
        run(d, ['./memory'], '1\nA\n24\n4\n2\nA\n3\n0\n', 'A 分配成功')
        print('OK  Memory allocation')


if __name__ == '__main__':
    test_examples()
