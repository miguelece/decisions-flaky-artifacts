"""Callee resolution on a small in-memory repository."""
from src.data.callees import CAP, Resolver, calls_in, declared_types, parse_class
from src.data.java import tokenize

FILES = {
    "src/test/java/p/FooTest.java": """
package p;
import static org.junit.Assert.assertEquals;
import static org.assertj.core.api.Assertions.assertThat;
import static p.util.Checks.*;
import java.util.List;
import p.util.Util;
import p.util.Helper;

public class FooTest extends BaseTest {
    private Helper helper = new Helper();
    private List<String> names;
    static { System.setProperty("k", "v"); }

    @Before
    public void setUp() { helper.reset(); }

    @Test(timeout = 1000)
    public void testIt() {
        int n = local(1);
        inherited();
        Util.compute(1, 2);
        Util.<String, Integer>pair(a, b);
        helper.run();
        this.helper.go(new java.util.HashMap<String, Integer>(), (x, y) -> x + y);
        names.add("x");
        assertEquals(1, n);
        checkAll("a", "b", "c");
        over(1);
        make().size();
        assertThat(n).isEqualTo(1);
        Runnable r = Helper::run;
        new Helper(1, 2);
        super.baseOnly();
        mystery.call();
    }

    private int local(int x) { return x; }
    private Helper make() { return helper; }
    void over(int a) { }
    void over(String a) { }
    void over(long a) { }
    void over(Object a) { }
}
""",
    "src/test/java/p/BaseTest.java": """
package p;
public abstract class BaseTest extends junit.framework.TestCase {
    @BeforeClass public static void once() { }
    protected void inherited() { }
    protected void baseOnly() { }
}
""",
    "src/main/java/p/util/Util.java": """
package p.util;
public class Util {
    public static int compute(int a, int b) { return a + b; }
    public static <A, B> Object pair(A a, B b) { return null; }
}
""",
    "src/main/java/p/util/Helper.java": """
package p.util;
public class Helper {
    public Helper() { }
    public Helper(int a, int b) { }
    public void reset() { }
    public void run() { }
    public void go(java.util.Map<String, Integer> m, java.util.function.BinaryOperator<Integer> f) { }
    public int size() { return 0; }
}
""",
    "src/main/java/p/util/Checks.java": """
package p.util;
public final class Checks {
    public static void checkAll(String... xs) { }
}
""",
}


def _resolver():
    def files(fq):
        rel = fq.replace(".", "/") + ".java"
        return [p for p in FILES if p.endswith("/" + rel)]
    return Resolver(files, FILES.__getitem__)


def _result():
    r = _resolver()
    cls = parse_class(FILES["src/test/java/p/FooTest.java"], "FooTest", "src/test/java/p/FooTest.java")
    test = next(m for m in cls.methods if m.name == "testIt")
    return cls, test, r.resolve(cls, test)


def test_parse_class_members_fields_setup_and_header():
    cls, test, _ = _result()
    assert cls.fq == "p.FooTest" and cls.extends == "BaseTest" and cls.imports["Util"] == "p.util.Util"
    assert cls.static_members == {"assertEquals": "org.junit.Assert", "assertThat": "org.assertj.core.api.Assertions"}
    assert cls.static_wildcards == ["p.util.Checks"]
    assert [m.name for m in cls.methods] == ["setUp", "testIt", "local", "make", "over", "over", "over", "over"]
    assert test.annotations == ["Test"] and test.arity == 0
    assert cls.fields == {"helper": "Helper", "names": "List"}
    assert cls.field_inits == ["    private Helper helper = new Helper();"]
    assert cls.init_blocks == ['    static { System.setProperty("k", "v"); }']


def test_calls_skip_constructors_references_and_keywords_and_count_arguments():
    cls, test, _ = _result()
    s, e = test.body
    calls = [(c.name, c.arity, c.receiver) for c in calls_in(cls.toks, s + 1, e - 1)]
    assert calls == [("local", 1, ""), ("inherited", 0, ""), ("compute", 2, "Util"), ("pair", 2, "Util"),
                     ("run", 0, "helper"), ("go", 2, "this.helper"), ("add", 1, "names"), ("assertEquals", 2, ""),
                     ("checkAll", 3, ""), ("over", 1, ""), ("make", 0, ""), ("size", 0, "?"),
                     ("assertThat", 1, ""), ("isEqualTo", 1, "?"), ("baseOnly", 0, "super"), ("call", 0, "mystery")]
    on = {c.name: c.on_call for c in calls_in(cls.toks, s + 1, e - 1)}
    assert cls.toks[on["size"]] == "make" and cls.toks[on["isEqualTo"]] == "assertThat" and on["local"] is None


def test_each_rule_resolves_its_calls_and_library_calls_are_skipped():
    _, _, res = _result()
    by = {c["name"]: c for c in res["calls"]}
    assert by["local"]["kind"] == "resolved" and by["local"]["matches"][0]["class"] == "p.FooTest"
    assert by["inherited"]["matches"][0]["class"] == "p.BaseTest"
    assert by["compute"]["rule"] == "receiver's declared type" and by["pair"]["kind"] == "resolved"
    assert by["run"]["matches"][0]["class"] == "p.util.Helper" and by["go"]["kind"] == "resolved"
    assert by["checkAll"]["rule"] == "static import" and by["checkAll"]["kind"] == "resolved"   # varargs
    assert by["size"]["rule"] == "callee's declared return type" and by["size"]["matches"][0]["class"] == "p.util.Helper"
    assert by["isEqualTo"]["kind"] == "library" and by["isEqualTo"]["rule"] == "on the result of a library call"
    assert by["baseOnly"]["rule"] == "supertypes" and by["baseOnly"]["kind"] == "resolved"
    assert by["add"]["kind"] == "library" and by["assertEquals"]["kind"] == "library"
    assert by["call"]["kind"] == "unresolved"                       # `mystery` is declared nowhere


def test_overloads_beyond_the_cap_are_a_cap_hit():
    _, _, res = _result()
    over = next(c for c in res["calls"] if c["name"] == "over")
    assert over["cap_hit"] and over["n_matches"] == CAP == 3


def test_setup_field_initializers_and_callee_code_in_call_order():
    _, _, res = _result()
    assert res["setup"] == ["    @Before\n    public void setUp() { helper.reset(); }"]
    assert res["setup_in_superclasses"] == 1                         # BaseTest's @BeforeClass, kept apart
    assert res["setup_inherited"] == ["    @BeforeClass public static void once() { }"]
    assert res["callees"][0] == "    private int local(int x) { return x; }"
    assert sum("void over" in c for c in res["callees"]) == 3 and len(res["callees"]) == len(set(res["callees"]))


def test_declared_types_reads_locals_params_generics_and_var():
    toks = tokenize("void m(Map<String, List<Integer>> a, int[] b) { final Foo f = x; var g = new p.Bar(); "
                    "for (Baz z : zs) { } a = b; }")
    assert declared_types(toks) == {"a": "Map", "b": "int", "f": "Foo", "g": "p.Bar", "z": "Baz"}    # base types


def test_a_call_on_an_interface_method_is_unresolved_under_its_own_rule():
    files = {"t/T.java": "package t; public class T { Svc svc; @Test public void t1() { svc.go(1); svc.stop(); } }",
             "t/Svc.java": "package t; public interface Svc { void go(int x); default void stop() { } }"}
    r = Resolver(lambda fq: [p for p in files if p == fq.replace(".", "/") + ".java"], files.__getitem__)
    t = r.load("t.T")
    assert r.load("t.Svc").abstract == [("go", 1)]
    res = r.resolve(t, next(m for m in t.methods if m.name == "t1"))
    assert [(c["name"], c["kind"], c["rule"]) for c in res["calls"]] == [
        ("go", "unresolved", "abstract or interface method (no body)"), ("stop", "resolved", "receiver's declared type")]


FIXES = {   # one case per bug the blind check found
    "q/T.java": """
package q;
import q.dao.Dao;
import java.util.concurrent.Callable;
public class T extends q.base.Base {
    Dao<String> dao;
    R r;
    @Test public void t1() {
        dao.create("x");
        new Outer.Inner();
        tm.call(new Callable<Void>() { public Void call() throws Exception { helper(); return null; } });
        ManyMaps m = new ManyMaps();
        m.init();
        context.start();
        r.stop("why");
    }
    void helper() { }
    private static class ManyMaps { void init() { } }
}
""",
    "q/dao/Dao.java": "package q.dao;\npublic interface Dao<T> extends lib.CloseableIterable<T> {\n int create(T t);\n}\n",
    "q/R.java": "package q;\npublic interface R extends lib.Server, q.Stoppable { }\n",
    "q/Stoppable.java": "package q;\npublic interface Stoppable {\n void stop(String why);\n}\n",
    "q/base/Base.java": "package q.base;\nimport q.ctx.Ctx;\npublic class Base {\n protected Ctx context;\n protected Tm tm;\n}\n",
    "q/ctx/Ctx.java": "package q.ctx;\npublic class Ctx {\n public void start() { }\n}\n",
}


def test_regressions_from_the_blind_check():
    r = Resolver(lambda fq: [p for p in FIXES if p == fq.replace(".", "/") + ".java"], FIXES.__getitem__)
    t = r.load("q.T")
    res = r.resolve(t, next(m for m in t.methods if m.name == "t1"))
    got = [(c["name"], c["kind"], c["rule"]) for c in res["calls"]]
    assert got == [
        ("create", "unresolved", "abstract or interface method (no body)"),   # not library: Dao declares it
        ("call", "library", "receiver type outside the repository"),          # tm's type Tm is in no file
        ("helper", "resolved", "class and supertypes"),                       # inside the anonymous class
        ("init", "resolved", "receiver's declared type"),                     # a nested class of the file
        ("start", "resolved", "receiver's declared type"),                    # field type read in Base's file
        ("stop", "unresolved", "abstract or interface method (no body)")]     # R's second supertype
    # `new Outer.Inner()` is a constructor and `public Void call()` a declaration: neither is listed


REVIEW = {   # one case per finding of the resolver review
    "r/T.java": """
package r;
import static org.junit.Assert.assertTrue;
import static r.util.Checks.verifyAll;
import org.lib.Server;
import r.util.Outer.Builder;
import r.util.Outer;
public class T extends A implements Mixin {
    Server server;
    @Test public void t1() {
        assertEquals(1, 1);
        createClient();
        "abc".equals(x);
        T.class.getClassLoader();
        Mode.values();
        Mode.valueOf("A");
        Mode.A.label();
        new Helper(1).work();
        new Thread(() -> run()).start();
        Builder b = Outer.builder();
        b.withName("x");
        Outer.Builder b2 = Outer.builder();
        b2.withName("y");
        names.forEach(n -> n.toString());
        mixinHelper(1);
        verifyAll(1);
        record(1L);
        assertTrue(a > b, "msg");
        var h = Helper.make();
        h.work();
        this.getName();
        Config.MAPPER.readValue("x");
        server.start();
    }
    @Override protected Object createClient() { return null; }
    private static Object record(long offset) { return null; }
    protected void setUp() { }
    @BeforeMethod public void init() { }
}
""",
    "r/A.java": "package r;\npublic class A extends B { }\n",
    "r/B.java": "package r;\npublic class B extends C { protected Object createClient() { return new Object(); } }\n",
    "r/C.java": "package r;\npublic class C extends D { }\n",
    "r/D.java": "package r;\npublic class D extends junit.framework.TestCase { }\n",
    "r/Mixin.java": "package r;\npublic interface Mixin {\n default void mixinHelper(int x) { }\n}\n",
    "r/Mode.java": "package r;\npublic enum Mode {\n A, B;\n public String label() { return name(); }\n}\n",
    "r/Helper.java": "package r;\npublic class Helper {\n public Helper(int x) { }\n public void work() { }\n public static Helper make() { return null; }\n}\n",
    "r/Config.java": "package r;\nimport com.fasterxml.jackson.databind.ObjectMapper;\npublic class Config {\n public static final ObjectMapper MAPPER = new ObjectMapper();\n}\n",
    "r/Server.java": "package r;\npublic class Server {\n public void start() { }\n}\n",          # shadowed by the import
    "r/util/Outer.java": "package r.util;\npublic class Outer {\n public static Builder builder() { return null; }\n"
                         " public static class Builder {\n  public Builder withName(String n) { return this; }\n }\n}\n",
    "r/util/Checks.java": "package r.util;\npublic class Checks extends BaseChecks { }\n",
    "r/util/BaseChecks.java": "package r.util;\npublic class BaseChecks {\n public static void verifyAll(int x) { }\n}\n",
}


def test_regressions_from_the_resolver_review():
    r = Resolver(lambda fq: [p for p in REVIEW if p == fq.replace(".", "/") + ".java"], REVIEW.__getitem__)
    t = r.load("r.T")
    res = r.resolve(t, next(m for m in t.methods if m.name == "t1"))
    got = {(c["name"], c["receiver"]): (c["kind"], c["n_matches"], c["arity"]) for c in res["calls"]}
    assert got[("assertEquals", "")][0] == "library"              # inherited from TestCase, five levels up
    assert got[("createClient", "")][:2] == ("resolved", 1)        # the override only, not Base's too
    assert got[("equals", '"')][0] == got[("getClassLoader", "T.class")][0] == "library"
    assert got[("values", "Mode")][0] == got[("valueOf", "Mode")][0] == "library"     # implicit enum methods
    assert got[("label", "Mode.A")][0] == "resolved"               # on an enum constant: the enum's own method
    assert got[("work", "new Helper")][0] == "resolved" and got[("start", "new Thread")][0] == "library"
    assert got[("withName", "b")][0] == got[("withName", "b2")][0] == "resolved"      # imported / qualified nested
    assert got[("toString", "n")][0] == "library"                  # Object member on an untyped lambda parameter
    assert got[("mixinHelper", "")][0] == "resolved" and got[("verifyAll", "")][0] == "resolved"
    assert got[("record", "")][0] == "resolved"                     # a method named `record` is parsed
    assert got[("assertTrue", "")][2] == 2                          # `a > b` is not a type argument
    assert got[("work", "h")][0] == "resolved"                      # `var` from a call: the name pool, not library
    assert got[("getName", "this")][0] == "library"
    assert got[("readValue", "Config.MAPPER")][0] == "library"     # the static field's type, ObjectMapper
    assert got[("start", "server")][0] == "library"                 # the single-type import shadows r.Server
    assert len(res["setup"]) == 2                                   # JUnit 3 setUp() and TestNG @BeforeMethod


def test_initializer_blocks_are_only_bare_and_static_blocks():
    src = ("package p;\npublic class K {\n  static { a(); }\n  { b(); }\n  @interface Marker { }\n"
           "  enum E { X { void f() { } }, Y }\n  static class N { }\n  void m() { }\n}\n")
    k = parse_class(src, "K", "K.java")
    assert k.init_blocks == ["  static { a(); }", "  { b(); }"] and [m.name for m in k.methods] == ["m"]


def test_inherited_test_method_is_resolved_in_its_own_file():
    files = {"t/A.java": "package t; public class A extends B { @Before public void s() { } }",
             "t/B.java": "package t; public class B { @Test public void t1() { helper(); } void helper() { } }"}
    r = Resolver(lambda fq: [p for p in files if p == fq.replace(".", "/") + ".java"], files.__getitem__)
    a, b = r.load("t.A"), r.load("t.B")
    res = r.resolve(a, next(m for m in b.methods if m.name == "t1"), owner=b)
    assert [c["kind"] for c in res["calls"]] == ["resolved"] and "@Before public void s()" in res["setup"][0]
