a = open(r'D:\灵动窗口_5200\work\out\classes3_new.dex', 'rb').read()
b = open(r'D:\灵动窗口_5200\work\target_classes3.dex', 'rb').read()
print(len(a), len(b))
n = 0
first = None
runs = []
i = 0
while i < min(len(a), len(b)):
    if a[i] != b[i]:
        j = i
        while j < len(a) and a[j] != b[j]:
            j += 1
        runs.append((i, j))
        n += j - i
        i = j
    else:
        i += 1
print('diff bytes:', n, 'runs:', len(runs))
print('first runs:', runs[:10])
print('last runs:', runs[-5:])
