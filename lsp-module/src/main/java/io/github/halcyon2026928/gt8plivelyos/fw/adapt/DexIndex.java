package io.github.halcyon2026928.gt8plivelyos.fw.adapt;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collection;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;

/**
 * 轻量 DEX 索引器：只解析 dex 头/字符串/类型/原型/字段/方法/类定义，
 * 不加载任何类，不触发静态初始化或隐藏 API。
 */
public final class DexIndex {

    public static final class MethodInfo {
        public final String name;
        public final String proto;
        public final int access;
        public MethodInfo(String name, String proto, int access) {
            this.name = name;
            this.proto = proto;
            this.access = access;
        }
        public String descriptor() {
            return name + proto;
        }
    }

    public static final class FieldInfo {
        public final String name;
        public final String type;
        public final int access;
        public FieldInfo(String name, String type, int access) {
            this.name = name;
            this.type = type;
            this.access = access;
        }
    }

    public static final class ClassInfo {
        public final String descriptor;
        public final String binaryName;
        public final int access;
        public final String superName;
        public final String sourceFile;
        public final List<String> interfaces = new ArrayList<>();
        public final List<MethodInfo> methods = new ArrayList<>();
        public final List<FieldInfo> fields = new ArrayList<>();
        public final String jarLabel;

        ClassInfo(String descriptor, int access, String superName, String sourceFile, String jarLabel) {
            this.descriptor = descriptor;
            this.binaryName = descriptorToBinary(descriptor);
            this.access = access;
            this.superName = superName;
            this.sourceFile = sourceFile;
            this.jarLabel = jarLabel;
        }

        public boolean isInterface() {
            return (access & 0x0200) != 0;
        }
    }

    public static final class JarResult {
        public final String label;
        public final File file;
        public final String md5;
        public final long size;
        public final DexIndex index;
        public final String error;
        public JarResult(String label, File file, String md5, long size, DexIndex index, String error) {
            this.label = label;
            this.file = file;
            this.md5 = md5;
            this.size = size;
            this.index = index;
            this.error = error;
        }
    }

    private final Map<String, ClassInfo> classes = new LinkedHashMap<>();

    private DexIndex() {
    }

    public static JarResult loadJar(String label, File jar) {
        if (jar == null || !jar.isFile()) {
            return new JarResult(label, jar, "", 0L, null, "JAR_MISSING");
        }
        String md5;
        try {
            md5 = md5(jar);
        } catch (Throwable t) {
            md5 = "?";
        }
        DexIndex idx = new DexIndex();
        try (ZipFile zip = new ZipFile(jar)) {
            java.util.Enumeration<? extends ZipEntry> en = zip.entries();
            int dexCount = 0;
            while (en.hasMoreElements()) {
                ZipEntry e = en.nextElement();
                String n = e.getName();
                if (e.isDirectory() || !n.endsWith(".dex")) continue;
                try (InputStream in = zip.getInputStream(e)) {
                    byte[] data = readAll(in);
                    parseDex(data, label, idx);
                    dexCount++;
                }
            }
            if (dexCount == 0) {
                return new JarResult(label, jar, md5, jar.length(), null, "NO_DEX");
            }
            return new JarResult(label, jar, md5, jar.length(), idx, null);
        } catch (Throwable t) {
            return new JarResult(label, jar, md5, jar.length(), null,
                    "JAR_PARSE_FAILED:" + t.getClass().getSimpleName() + ":" + t.getMessage());
        }
    }

    public ClassInfo getClass(String binaryName) {
        if (binaryName == null) return null;
        return classes.get("L" + binaryName.replace('.', '/') + ";");
    }

    public Collection<ClassInfo> allClasses() {
        return classes.values();
    }

    public int classCount() {
        return classes.size();
    }

    public int methodCount() {
        int n = 0;
        for (ClassInfo c : classes.values()) n += c.methods.size();
        return n;
    }

    public int fieldCount() {
        int n = 0;
        for (ClassInfo c : classes.values()) n += c.fields.size();
        return n;
    }

    private static void parseDex(byte[] data, String jarLabel, DexIndex out) throws IOException {
        if (data == null || data.length < 112
                || data[0] != 'd' || data[1] != 'e' || data[2] != 'x' || data[3] != '\n') {
            throw new IOException("bad dex magic");
        }
        ByteBuffer b = ByteBuffer.wrap(data).order(ByteOrder.LITTLE_ENDIAN);
        int endian = b.getInt(40);
        if (endian == 0x78563412) {
            b.order(ByteOrder.BIG_ENDIAN);
        } else if (endian != 0x12345678) {
            throw new IOException("bad endian tag");
        }
        int stringIdsSize = b.getInt(56);
        int stringIdsOff = b.getInt(60);
        int typeIdsSize = b.getInt(64);
        int typeIdsOff = b.getInt(68);
        int protoIdsSize = b.getInt(72);
        int protoIdsOff = b.getInt(76);
        int fieldIdsSize = b.getInt(80);
        int fieldIdsOff = b.getInt(84);
        int methodIdsSize = b.getInt(88);
        int methodIdsOff = b.getInt(92);
        int classDefsSize = b.getInt(96);
        int classDefsOff = b.getInt(100);

        String[] strings = new String[stringIdsSize];
        for (int i = 0; i < stringIdsSize; i++) {
            int off = b.getInt(stringIdsOff + i * 4);
            strings[i] = readDexString(data, off);
        }
        int[] typeStringIdx = new int[typeIdsSize];
        for (int i = 0; i < typeIdsSize; i++) {
            typeStringIdx[i] = b.getInt(typeIdsOff + i * 4);
        }
        String[] protoCache = new String[protoIdsSize];
        boolean[] protoDone = new boolean[protoIdsSize];

        for (int ci = 0; ci < classDefsSize; ci++) {
            int base = classDefsOff + ci * 32;
            int classIdx = b.getInt(base);
            int access = b.getInt(base + 4);
            int superIdx = b.getInt(base + 8);
            int interfacesOff = b.getInt(base + 12);
            int sourceIdx = b.getInt(base + 16);
            int classDataOff = b.getInt(base + 24);
            String desc = typeDesc(typeStringIdx, strings, classIdx);
            if (desc == null) continue;
            String superRaw = superIdx == 0xffffffff ? null
                    : typeDesc(typeStringIdx, strings, superIdx);
            String superName = superRaw == null ? null : descriptorToBinary(superRaw);
            String source = (sourceIdx == 0xffffffff || sourceIdx < 0 || sourceIdx >= strings.length)
                    ? null : strings[sourceIdx];
            ClassInfo info = out.classes.get(desc);
            if (info == null) {
                info = new ClassInfo(desc, access, superName, source, jarLabel);
                out.classes.put(desc, info);
            }
            if (interfacesOff != 0) {
                int size = b.getInt(interfacesOff);
                for (int i = 0; i < size; i++) {
                    int tIdx = b.getShort(interfacesOff + 4 + i * 2) & 0xffff;
                    String id = typeDesc(typeStringIdx, strings, tIdx);
                    if (id != null && !info.interfaces.contains(id)) info.interfaces.add(id);
                }
            }
            if (classDataOff != 0) {
                int[] pos = new int[]{classDataOff};
                int staticFields = readUleb(data, pos);
                int instanceFields = readUleb(data, pos);
                int directMethods = readUleb(data, pos);
                int virtualMethods = readUleb(data, pos);
                int fieldIdx = 0;
                for (int i = 0; i < staticFields; i++) {
                    fieldIdx += readUleb(data, pos);
                    int fAccess = readUleb(data, pos);
                    addField(info, fieldIdx, fieldIdsSize, fieldIdsOff, fAccess, b,
                            typeStringIdx, strings);
                }
                fieldIdx = 0;
                for (int i = 0; i < instanceFields; i++) {
                    fieldIdx += readUleb(data, pos);
                    int fAccess = readUleb(data, pos);
                    addField(info, fieldIdx, fieldIdsSize, fieldIdsOff, fAccess, b,
                            typeStringIdx, strings);
                }
                int methodIdx = 0;
                for (int i = 0; i < directMethods; i++) {
                    methodIdx += readUleb(data, pos);
                    int mAccess = readUleb(data, pos);
                    readUleb(data, pos); // code_off
                    addMethod(info, methodIdx, methodIdsSize, methodIdsOff, mAccess,
                            protoIdsOff, protoCache, protoDone, b, typeStringIdx, strings);
                }
                methodIdx = 0;
                for (int i = 0; i < virtualMethods; i++) {
                    methodIdx += readUleb(data, pos);
                    int mAccess = readUleb(data, pos);
                    readUleb(data, pos); // code_off
                    addMethod(info, methodIdx, methodIdsSize, methodIdsOff, mAccess,
                            protoIdsOff, protoCache, protoDone, b, typeStringIdx, strings);
                }
            }
        }
    }

    private static void addField(ClassInfo info, int fieldIdx, int fieldIdsSize, int fieldIdsOff,
                                 int fAccess, ByteBuffer b, int[] typeStringIdx, String[] strings) {
        if (fieldIdx < 0 || fieldIdx >= fieldIdsSize) return;
        int fb = fieldIdsOff + fieldIdx * 8;
        int typeIdx = b.getShort(fb + 2) & 0xffff;
        int nameIdx = b.getInt(fb + 4);
        if (nameIdx < 0 || nameIdx >= strings.length) return;
        String type = typeDesc(typeStringIdx, strings, typeIdx);
        info.fields.add(new FieldInfo(strings[nameIdx], type == null ? "?" : type, fAccess));
    }

    private static void addMethod(ClassInfo info, int methodIdx, int methodIdsSize, int methodIdsOff,
                                  int mAccess, int protoIdsOff, String[] protoCache, boolean[] protoDone,
                                  ByteBuffer b, int[] typeStringIdx, String[] strings) {
        if (methodIdx < 0 || methodIdx >= methodIdsSize) return;
        int mb = methodIdsOff + methodIdx * 8;
        int protoIdx = b.getShort(mb + 2) & 0xffff;
        int nameIdx = b.getInt(mb + 4);
        if (nameIdx < 0 || nameIdx >= strings.length) return;
        if (protoIdx < 0 || protoIdx >= protoCache.length) return;
        if (!protoDone[protoIdx]) {
            protoCache[protoIdx] = protoOf(protoIdx, protoIdsOff, b, typeStringIdx, strings);
            protoDone[protoIdx] = true;
        }
        info.methods.add(new MethodInfo(strings[nameIdx],
                protoCache[protoIdx] == null ? "()?" : protoCache[protoIdx], mAccess));
    }

    private static String protoOf(int protoIdx, int protoIdsOff, ByteBuffer b,
                                  int[] typeStringIdx, String[] strings) {
        int base = protoIdsOff + protoIdx * 12;
        int returnTypeIdx = b.getInt(base + 4);
        int paramsOff = b.getInt(base + 8);
        StringBuilder sb = new StringBuilder("(");
        if (paramsOff != 0) {
            int size = b.getInt(paramsOff);
            for (int i = 0; i < size; i++) {
                int tIdx = b.getShort(paramsOff + 4 + i * 2) & 0xffff;
                String d = typeDesc(typeStringIdx, strings, tIdx);
                sb.append(d == null ? "?" : d);
            }
        }
        sb.append(')');
        String r = typeDesc(typeStringIdx, strings, returnTypeIdx);
        sb.append(r == null ? "?" : r);
        return sb.toString();
    }

    private static String typeDesc(int[] typeStringIdx, String[] strings, int typeIdx) {
        if (typeIdx < 0 || typeIdx >= typeStringIdx.length) return null;
        int si = typeStringIdx[typeIdx];
        if (si < 0 || si >= strings.length) return null;
        return strings[si];
    }

    private static String descriptorToBinary(String descriptor) {
        if (descriptor == null) return "?";
        String d = descriptor;
        if (d.startsWith("L") && d.endsWith(";")) d = d.substring(1, d.length() - 1);
        return d.replace('/', '.');
    }

    private static int readUleb(byte[] data, int[] pos) {
        int result = 0;
        int shift = 0;
        int p = pos[0];
        while (p < data.length && shift < 35) {
            int v = data[p++] & 0xff;
            result |= (v & 0x7f) << shift;
            if ((v & 0x80) == 0) break;
            shift += 7;
        }
        pos[0] = p;
        return result;
    }

    private static String readDexString(byte[] data, int off) {
        int[] pos = new int[]{off};
        readUleb(data, pos); // utf16 size
        int start = pos[0];
        int end = start;
        while (end < data.length && data[end] != 0) end++;
        return new String(data, start, end - start, StandardCharsets.UTF_8);
    }

    private static byte[] readAll(InputStream in) throws IOException {
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        byte[] buf = new byte[65536];
        int n;
        while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
        return out.toByteArray();
    }

    private static String md5(File f) throws Exception {
        java.security.MessageDigest md = java.security.MessageDigest.getInstance("MD5");
        try (InputStream in = new java.io.FileInputStream(f)) {
            byte[] buf = new byte[65536];
            int n;
            while ((n = in.read(buf)) > 0) md.update(buf, 0, n);
        }
        StringBuilder sb = new StringBuilder();
        for (byte x : md.digest()) sb.append(String.format("%02x", x & 0xff));
        return sb.toString();
    }
}
