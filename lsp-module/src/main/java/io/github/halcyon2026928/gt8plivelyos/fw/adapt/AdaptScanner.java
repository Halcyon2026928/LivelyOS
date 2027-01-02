package io.github.halcyon2026928.gt8plivelyos.fw.adapt;

import java.io.File;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;

/** 扫描模块内两个 payload jar，对照 AdaptSpec 输出适配日志。纯 Java，可在 JVM 上直接自测。 */
public final class AdaptScanner {

    private AdaptScanner() {
    }

    private static final class Found {
        final DexIndex.JarResult jar;
        final DexIndex.ClassInfo cls;
        Found(DexIndex.JarResult jar, DexIndex.ClassInfo cls) {
            this.jar = jar;
            this.cls = cls;
        }
    }

    private static final class Line {
        final String level;
        final String text;
        Line(String level, String text) {
            this.level = level;
            this.text = text;
        }
    }

    public static String scan(String header, String[] labels, File[] files) {
        List<DexIndex.JarResult> jars = new ArrayList<>();
        if (files != null) {
            for (int i = 0; i < files.length; i++) {
                String label = labels != null && i < labels.length ? labels[i]
                        : (files[i] == null ? ("jar" + i) : files[i].getName());
                jars.add(DexIndex.loadJar(label, files[i]));
            }
        }
        StringBuilder out = new StringBuilder();
        if (header != null && !header.isEmpty()) out.append(header).append('\n');
        out.append("== LivelyOS 适配扫描 ==\n");
        for (DexIndex.JarResult r : jars) {
            out.append("JAR|").append(safe(r.label))
                    .append("|size=").append(r.size)
                    .append("|md5=").append(r.error == null ? r.md5 : "?");
            if (r.error != null) {
                out.append("|status=").append(safe(r.error));
            } else {
                out.append("|status=OK|classes=").append(r.index.classCount())
                        .append("|methods=").append(r.index.methodCount())
                        .append("|fields=").append(r.index.fieldCount());
            }
            out.append('\n');
        }

        List<Line> miss = new ArrayList<>();
        List<Line> warn = new ArrayList<>();
        List<Line> ok = new ArrayList<>();
        int okCount = 0;
        int warnCount = 0;
        int missCount = 0;
        for (AdaptSpec.Check c : AdaptSpec.checks()) {
            Line line = checkOne(c, jars);
            if (line == null) continue;
            if ("MISS".equals(line.level)) {
                missCount++;
                miss.add(line);
            } else if ("WARN".equals(line.level)) {
                warnCount++;
                warn.add(line);
            } else {
                okCount++;
                ok.add(line);
            }
        }
        out.append("SUMMARY|OK=").append(okCount)
                .append("|WARN=").append(warnCount)
                .append("|MISS=").append(missCount)
                .append("|TOTAL=").append(okCount + warnCount + missCount).append('\n');

        if (!miss.isEmpty()) {
            out.append("== 不适配 / 缺失（先处理这里） ==\n");
            for (Line l : miss) out.append(l.text).append('\n');
        }
        if (!warn.isEmpty()) {
            out.append("== 疑似接口或签名变化（核对这里） ==\n");
            for (Line l : warn) out.append(l.text).append('\n');
        }
        out.append("== 命中明细 ==\n");
        for (Line l : ok) out.append(l.text).append('\n');
        return out.toString();
    }

    private static Line checkOne(AdaptSpec.Check c, List<DexIndex.JarResult> jars) {
        Found found = findClass(jars, c.className);
        String feature = safe(c.feature);
        if (found == null) {
            String cand = classCandidates(c.className, c.anchor, jars);
            String text = "ADAPT|MISS|feature=" + feature + "|kind=" + kindName(c.kind)
                    + "|class=" + c.className
                    + (c.member == null ? "" : "|member=" + c.member)
                    + "|reason=" + (c.required ? "class_missing" : "optional_class_missing")
                    + "|candidates=" + (cand.isEmpty() ? "-" : cand);
            return new Line("MISS", text);
        }
        DexIndex.ClassInfo cls = found.cls;
        if (c.kind == AdaptSpec.KIND_CLASS) {
            if (c.expectInterface && !cls.isInterface()) {
                String text = "ADAPT|WARN|feature=" + feature + "|kind=CLASS|class=" + c.className
                        + "|reason=expected_interface_but_class|actual=class|jar=" + found.jar.label;
                return new Line("WARN", text);
            }
            if (!c.expectInterface && cls.isInterface()) {
                String text = "ADAPT|WARN|feature=" + feature + "|kind=CLASS|class=" + c.className
                        + "|reason=expected_class_but_interface|actual=interface|jar=" + found.jar.label;
                return new Line("WARN", text);
            }
            String text = "ADAPT|OK|feature=" + feature + "|kind=CLASS|class=" + c.className
                    + "|jar=" + found.jar.label
                    + "|type=" + (cls.isInterface() ? "interface" : "class")
                    + "|methods=" + cls.methods.size()
                    + "|fields=" + cls.fields.size()
                    + "|interfaces=" + (cls.interfaces.isEmpty() ? "-" : join(cls.interfaces, ","));
            return new Line("OK", text);
        }
        if (c.kind == AdaptSpec.KIND_METHOD) {
            List<DexIndex.MethodInfo> sameName = new ArrayList<>();
            for (DexIndex.MethodInfo mi : cls.methods) {
                if (mi.name.equals(c.member)) sameName.add(mi);
            }
            if (sameName.isEmpty()) {
                String cand = methodCandidates(cls, c.member, c.expect, c.anchor);
                String text = "ADAPT|MISS|feature=" + feature + "|kind=METHOD|class=" + c.className
                        + "|method=" + c.member
                        + "|expect=" + (c.expect == null || c.expect.isEmpty() ? "any" : c.expect)
                        + "|jar=" + found.jar.label
                        + "|candidates=" + (cand.isEmpty() ? "-" : cand);
                return new Line("MISS", text);
            }
            DexIndex.MethodInfo exact = null;
            List<String> protos = new ArrayList<>();
            for (DexIndex.MethodInfo mi : sameName) {
                protos.add(mi.proto);
                if (c.expect == null || c.expect.isEmpty() || c.expect.equals(mi.proto)) {
                    exact = mi;
                    break;
                }
            }
            if (exact == null) {
                String text = "ADAPT|WARN|feature=" + feature + "|kind=METHOD|class=" + c.className
                        + "|method=" + c.member + "|expect=" + c.expect
                        + "|found=" + join(protos, ",") + "|jar=" + found.jar.label
                        + "|reason=method_name_exists_proto_mismatch";
                return new Line("WARN", text);
            }
            String text = "ADAPT|OK|feature=" + feature + "|kind=METHOD|class=" + c.className
                    + "|method=" + c.member + "|found=" + exact.descriptor()
                    + "|jar=" + found.jar.label;
            return new Line("OK", text);
        }
        // field
        List<DexIndex.FieldInfo> fields = new ArrayList<>();
        for (DexIndex.FieldInfo fi : cls.fields) {
            if (fi.name.equals(c.member)) fields.add(fi);
        }
        if (fields.isEmpty()) {
            String cand = fieldCandidates(cls, c.member, c.anchor);
            String text = "ADAPT|MISS|feature=" + feature + "|kind=FIELD|class=" + c.className
                    + "|field=" + c.member
                    + "|expect=" + (c.expect == null || c.expect.isEmpty() ? "any" : c.expect)
                    + "|jar=" + found.jar.label
                    + "|candidates=" + (cand.isEmpty() ? "-" : cand);
            return new Line("MISS", text);
        }
        DexIndex.FieldInfo exact = null;
        List<String> types = new ArrayList<>();
        for (DexIndex.FieldInfo fi : fields) {
            types.add(fi.type);
            if (c.expect == null || c.expect.isEmpty() || c.expect.equals(fi.type)) {
                exact = fi;
                break;
            }
        }
        if (exact == null) {
            String text = "ADAPT|WARN|feature=" + feature + "|kind=FIELD|class=" + c.className
                    + "|field=" + c.member + "|expect=" + c.expect
                    + "|found=" + join(types, ",") + "|jar=" + found.jar.label
                    + "|reason=field_name_exists_type_mismatch";
            return new Line("WARN", text);
        }
        return new Line("OK", "ADAPT|OK|feature=" + feature + "|kind=FIELD|class=" + c.className
                + "|field=" + c.member + "|found=" + exact.type + "|jar=" + found.jar.label);
    }

    private static Found findClass(List<DexIndex.JarResult> jars, String className) {
        for (DexIndex.JarResult r : jars) {
            if (r.error != null || r.index == null) continue;
            DexIndex.ClassInfo c = r.index.getClass(className);
            if (c != null) return new Found(r, c);
        }
        return null;
    }

    private static String classCandidates(String className, String anchor, List<DexIndex.JarResult> jars) {
        String simple = className;
        int dot = simple.lastIndexOf('.');
        if (dot >= 0) simple = simple.substring(dot + 1);
        String simpleLow = simple.toLowerCase(java.util.Locale.ROOT);
        List<String> tokens = tokens(simple);
        List<Cand> cands = new ArrayList<>();
        for (DexIndex.JarResult r : jars) {
            if (r.error != null || r.index == null) continue;
            for (DexIndex.ClassInfo c : r.index.allClasses()) {
                int score = 0;
                String n = c.binaryName;
                String low = n.toLowerCase(java.util.Locale.ROOT);
                if (low.equals(className.toLowerCase(java.util.Locale.ROOT))) score = 1000;
                else if (low.endsWith("." + simpleLow)) score = 900;
                else if (low.contains(simpleLow)) score = 800;
                if (score == 0 && c.sourceFile != null) {
                    String sf = c.sourceFile.toLowerCase(java.util.Locale.ROOT);
                    if (sf.contains(simpleLow)) score = 700;
                }
                if (anchor != null && !anchor.isEmpty()) {
                    for (DexIndex.MethodInfo mi : c.methods) {
                        if (mi.name.equals(anchor)) { score = Math.max(score, 650); break; }
                        if (mi.name.toLowerCase(java.util.Locale.ROOT)
                                .contains(anchor.toLowerCase(java.util.Locale.ROOT))) {
                            score = Math.max(score, 450);
                        }
                    }
                    if (score < 450) {
                        for (DexIndex.FieldInfo fi : c.fields) {
                            if (fi.name.equals(anchor)) { score = Math.max(score, 640); break; }
                        }
                    }
                }
                if (score == 0 && tokens.size() > 1) {
                    int hit = 0;
                    for (String t : tokens) {
                        if (t.length() >= 3 && low.contains(t.toLowerCase(java.util.Locale.ROOT))) hit++;
                    }
                    if (hit >= Math.max(2, tokens.size() - 1)) score = 300 + hit * 20;
                }
                if (score > 0) {
                    cands.add(new Cand(r.label + ":" + c.binaryName
                            + (c.sourceFile == null ? "" : "(src=" + c.sourceFile + ")"), score));
                }
            }
        }
        return top(cands, 6);
    }

    private static String methodCandidates(DexIndex.ClassInfo cls, String name, String expect, String anchor) {
        String lowName = name.toLowerCase(java.util.Locale.ROOT);
        List<Cand> cands = new ArrayList<>();
        for (DexIndex.MethodInfo mi : cls.methods) {
            int score = 0;
            String ml = mi.name.toLowerCase(java.util.Locale.ROOT);
            if (mi.name.equals(name)) score = 1000;
            else if (ml.contains(lowName) || lowName.contains(ml) && ml.length() >= 4) score = 800;
            if (anchor != null && !anchor.isEmpty()
                    && mi.name.toLowerCase(java.util.Locale.ROOT)
                    .contains(anchor.toLowerCase(java.util.Locale.ROOT))) {
                score = Math.max(score, 700);
            }
            if (expect != null && !expect.isEmpty() && expect.equals(mi.proto)) {
                score += 250;
            }
            if (score > 0) cands.add(new Cand(mi.descriptor(), score));
        }
        return top(cands, 5);
    }

    private static String fieldCandidates(DexIndex.ClassInfo cls, String name, String anchor) {
        String low = name.toLowerCase(java.util.Locale.ROOT);
        List<Cand> cands = new ArrayList<>();
        for (DexIndex.FieldInfo fi : cls.fields) {
            int score = 0;
            if (fi.name.equals(name)) score = 1000;
            else if (fi.name.toLowerCase(java.util.Locale.ROOT).contains(low)
                    || low.contains(fi.name.toLowerCase(java.util.Locale.ROOT))
                    && fi.name.length() >= 4) score = 700;
            if (anchor != null && !anchor.isEmpty()
                    && fi.name.toLowerCase(java.util.Locale.ROOT)
                    .contains(anchor.toLowerCase(java.util.Locale.ROOT))) {
                score = Math.max(score, 650);
            }
            if (score > 0) cands.add(new Cand(fi.name + ":" + fi.type, score));
        }
        return top(cands, 5);
    }

    private static List<String> tokens(String s) {
        List<String> out = new ArrayList<>();
        StringBuilder cur = new StringBuilder();
        for (int i = 0; i < s.length(); i++) {
            char ch = s.charAt(i);
            if (ch == '$' || ch == '_') {
                if (cur.length() > 0) { out.add(cur.toString()); cur.setLength(0); }
                continue;
            }
            if (Character.isUpperCase(ch) && cur.length() > 0) {
                out.add(cur.toString());
                cur.setLength(0);
            }
            cur.append(ch);
        }
        if (cur.length() > 0) out.add(cur.toString());
        return out;
    }

    private static final class Cand {
        final String text;
        final int score;
        Cand(String text, int score) { this.text = text; this.score = score; }
    }

    private static String top(List<Cand> cands, int limit) {
        Collections.sort(cands, new Comparator<Cand>() {
            @Override
            public int compare(Cand a, Cand b) {
                return Integer.compare(b.score, a.score);
            }
        });
        StringBuilder sb = new StringBuilder();
        int n = 0;
        String last = null;
        for (Cand c : cands) {
            if (last != null && last.equals(c.text)) continue;
            last = c.text;
            if (n > 0) sb.append(',');
            sb.append(c.text);
            n++;
            if (n >= limit) break;
        }
        return sb.toString();
    }

    private static String kindName(int kind) {
        return kind == AdaptSpec.KIND_CLASS ? "CLASS"
                : kind == AdaptSpec.KIND_METHOD ? "METHOD" : "FIELD";
    }

    private static String join(List<String> list, String sep) {
        StringBuilder sb = new StringBuilder();
        for (String s : list) {
            if (sb.length() > 0) sb.append(sep);
            sb.append(s);
        }
        return sb.toString();
    }

    private static String safe(String s) {
        if (s == null) return "";
        return s.replace('\n', ' ').replace('\r', ' ').replace('|', '/');
    }
}
