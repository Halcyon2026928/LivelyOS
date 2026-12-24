import io

p = r'module\flexwin_port\post-fs-data.sh'
s = io.open(p, encoding='utf-8', errors='ignore').read()
start = s.find('# 官方资源包软链')
if start >= 0:
    end = s.find('fi\n', start)
    end = s.find('\n', end) + 1
    s = s[:start] + s[end:]
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
    print('removed link block')
else:
    print('block not found')

print('--- head ---')
print('\n'.join(s.splitlines()[:14]))
