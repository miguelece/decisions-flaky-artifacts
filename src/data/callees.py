"""The code a test calls, one level deep, on `java.token_offsets`' tokens.

For a test method in its class file at the test's commit:

* **Calls.** Every `name(` in the method body that is a method call: not a declaration (a method of an
  anonymous or local class), a constructor (`new T(`, `new a.B(`, `this(`, `super(`), a keyword, an
  annotation or a method reference (`X::m`). Each call has its argument count and its receiver.
* **Resolution**, one level, in this order:
  - unqualified `m(...)` and `this.m(...)`: the test class, then its supertypes in the repository (classes it
    extends, interfaces it implements, followed up to `MAX_SUPER` levels), then statically imported
    repository classes and their supertypes; `super.m(...)`: the supertypes;
  - `T.m(...)` with T a type, `v.m(...)` with v a parameter, local or field (the class's or a supertype's)
    of declared type T, `this.f.m(...)` with f a field, `T.F.m(...)` with F a static field of T, and
    `new T(...).m(...)`: T's class and its supertypes, when T is a repository type. A field's type is read in
    the file that declares the field; a type declared in the same file (a nested class) comes first; an
    imported nested type (`import a.Outer.Inner`, `Outer.Inner`) is read from its outer class's file; a
    single-type import shadows a same-package class;
  - `f(...).m(...)`, a call on the result of an earlier call: when `f` is a repository method, its declared
    return type's class and supertypes; when `f` is a library call, `m` is a library call too;
  - any other receiver (`obj.field.m(...)`, an untyped lambda parameter, a `var` or a type variable, a call
    on an unresolved call's result): the methods of that name and arity in the repository classes the test
    file refers to (its imports, the classes of its package it names, the declared types of its fields,
    parameters and locals). These guesses are the rule "name and arity in referenced classes".
  A method matches on name and arity; a varargs method matches any count from its fixed parameters on.
  Within one type hierarchy an overridden method is not matched again. All matches are taken, in the order
  above and then file order, up to `CAP`; a call with more is a cap hit.
* **Library calls** are skipped: a receiver type or static import outside the repository (the JDK, JUnit,
  Mockito, ...); a string literal or `T.class` receiver; an unqualified call with no repository match in a
  class whose supertypes leave the repository or that imports static members from outside it; a call with no
  match on a repository type whose supertypes leave the repository; `java.lang.Object`'s methods and an
  enum's implicit methods with no repository match; a call on a library call's result.
* **Unresolved**: every other call. A call whose receiver type declares the method without a body (an
  interface or abstract method) is unresolved too, under its own rule: there is no code to add.
* **Setup**: the test class's own setup methods (`@Before`, `@BeforeEach`, `@BeforeClass`, `@BeforeAll`,
  TestNG's `@BeforeMethod`, `@BeforeTest`, `@BeforeClass`, `@BeforeSuite`, `@BeforeGroups`, and a JUnit 3
  `setUp()`), its field initializers (fields declared with `=`) and its initializer blocks; and, separately
  (`setup_inherited`), the setup methods of its repository supertypes, which run before the test too (project decision,
  2026-10-27: included after the class's own).

Types come from declarations only (plus `var x = new T(...)`); there is no other type inference.
"""
from dataclasses import dataclass, field

from .java import token_offsets

MAX_SUPER = 8                      # levels of supertypes followed (deep test hierarchies: oozie's run to 5)
CAP = 3                            # matches kept per call
SETUP_ANNOTATIONS = {"Before", "BeforeEach", "BeforeClass", "BeforeAll",
                     "BeforeMethod", "BeforeTest", "BeforeSuite", "BeforeGroups"}
OBJECT_METHODS = {("toString", 0), ("equals", 1), ("hashCode", 0), ("getClass", 0), ("wait", 0), ("wait", 1),
                  ("wait", 2), ("notify", 0), ("notifyAll", 0), ("clone", 0), ("finalize", 0)}
ENUM_METHODS = {("values", 0), ("valueOf", 1), ("name", 0), ("ordinal", 0), ("compareTo", 1),
                ("getDeclaringClass", 0)}
_KEYWORDS = {"if", "for", "while", "switch", "catch", "synchronized", "return", "try", "throw", "assert", "new",
             "super", "this", "else", "case", "do", "finally", "instanceof", "yield"}
_NOT_A_TYPE = _KEYWORDS | {"public", "private", "protected", "static", "final", "abstract", "default", "throws"}
_MODIFIERS = {"public", "private", "protected", "static", "final", "transient", "volatile", "abstract",
              "synchronized", "native", "strictfp", "default", "sealed"}
_PRIMITIVES = {"boolean", "byte", "char", "short", "int", "long", "float", "double", "void"}
_TYPE_DECL = {"class", "interface", "enum", "record"}
_CLOSE_ANGLE = {">": 1, ">>": 2, ">>>": 3}


def _is_id(t):
    return bool(t) and (t[0].isalpha() or t[0] in "_$") and all(c.isalnum() or c in "_$" for c in t)


def _close(toks, i, open_, close):
    """Index just after the bracket that closes `toks[i]` (an `open_`)."""
    depth = 0
    while i < len(toks):
        depth += toks[i] == open_
        depth -= toks[i] == close
        i += 1
        if depth == 0:
            return i
    return i


def _close_angle(toks, i):
    """Index just after the `>` that closes the `<` at `toks[i]` (`>>` and `>>>` close two and three)."""
    depth = 0
    while i < len(toks):
        depth += toks[i] == "<"
        depth -= _CLOSE_ANGLE.get(toks[i], 0)
        i += 1
        if depth <= 0:
            return i
    return i


def _open_angle(toks, j):
    """Index of the `<` matching the `>` at `toks[j]`, or -1."""
    depth, k = 0, j
    while k >= 0:
        depth += _CLOSE_ANGLE.get(toks[k], 0)
        depth -= toks[k] == "<"
        if depth <= 0:
            return k
        k -= 1
    return -1


def _groups(toks, angles=True):
    """Top-level comma-separated groups of `toks` (brackets nested; generics too with `angles`). Call arguments
    are split with `angles=False`, since `<` and `>` there are comparisons once type arguments are dropped."""
    out, cur, depth = [], [], 0
    for t in toks:
        if t in ("(", "[", "{") or (angles and t == "<"):
            depth += 1
        elif t in (")", "]", "}"):
            depth -= 1
        elif angles and t in _CLOSE_ANGLE:
            depth -= _CLOSE_ANGLE[t]
        if t == "," and depth == 0:
            out.append(cur)
            cur = []
        else:
            cur.append(t)
    return [g for g in out + [cur] if g]


def _skip_annotation(toks, i):
    """Index after the annotation starting at `toks[i] == "@"` (its name chain and argument list)."""
    j = i + 2
    while j + 1 < len(toks) and toks[j] == ".":
        j += 2
    if j < len(toks) and toks[j] == "(":
        j = _close(toks, j, "(", ")")
    return j


def _without_annotations(toks):
    """`toks` with every annotation (`@Name`, `@a.b.Name(args)`) removed."""
    out, i = [], 0
    while i < len(toks):
        if toks[i] == "@" and i + 1 < len(toks) and toks[i + 1] != "interface":
            i = _skip_annotation(toks, i)
        else:
            out.append(toks[i])
            i += 1
    return out


def _annotations(toks, s, e):
    """Simple names of the annotations in toks[s:e]."""
    out = []
    for j in range(s, e - 1):
        if toks[j] == "@" and _is_id(toks[j + 1]) and toks[j + 1] != "interface":
            k = j + 1
            while k + 2 < e and toks[k + 1] == "." and _is_id(toks[k + 2]):
                k += 2
            out.append(toks[k])
    return out


def _type_parameters(toks, i):
    """Names declared by the type-parameter list `<...>` starting at `toks[i]` (empty if there is none)."""
    if i >= len(toks) or toks[i] != "<":
        return set()
    end, out, depth = _close_angle(toks, i), set(), 0
    for j in range(i, end):
        depth += toks[j] == "<"
        depth -= _CLOSE_ANGLE.get(toks[j], 0)
        if depth == 1 and _is_id(toks[j]) and toks[j - 1] in ("<", ","):
            out.add(toks[j])
    return out


@dataclass
class Method:
    name: str
    arity: int
    varargs: bool
    annotations: list
    cls: str
    path: str
    code: str
    params: dict = field(default_factory=dict)       # parameter name -> declared type, in order
    body: tuple = (0, 0)                             # token span of the body in the file, braces included
    constructor: bool = False
    returns: str = None                              # declared return type (base name)
    type_params: set = field(default_factory=set)    # the method's own type parameters
    info: object = field(default=None, compare=False, repr=False)    # the ClassInfo declaring it

    def accepts(self, n):
        return n == self.arity or (self.varargs and n >= self.arity - 1)

    @property
    def signature(self):
        return self.name, tuple(self.params.values())


@dataclass
class ClassInfo:
    fq: str
    name: str
    path: str
    package: str
    imports: dict                                     # simple name -> fully qualified
    wildcards: list                                   # packages imported with `.*`
    static_members: dict                              # statically imported member -> its class
    static_wildcards: list                            # classes imported with `import static C.*`
    extends: str = None                               # the first type after `extends`
    supers: list = field(default_factory=list)        # every type after `extends` and `implements`
    kind: str = "class"                               # class, interface, enum or record
    type_params: set = field(default_factory=set)     # the class's type parameters
    file_types: set = field(default_factory=set)      # every type its file declares (nested ones included)
    methods: list = field(default_factory=list)
    fields: dict = field(default_factory=dict)        # field name -> declared type
    field_inits: list = field(default_factory=list)   # source of fields declared with `=`
    init_blocks: list = field(default_factory=list)   # source of `{ ... }` and `static { ... }` blocks
    abstract: list = field(default_factory=list)      # (name, arity) of methods declared without a body
    toks: list = field(default_factory=list)          # the file's code tokens


def _header(toks):
    """(package, imports, wildcard packages, static members, static wildcard classes) of a file."""
    pkg, imports, wild, smem, swild, i = "", {}, [], {}, [], 0
    while i < len(toks):
        if toks[i] in ("package", "import") and (i == 0 or toks[i - 1] in (";", "}")):
            static = toks[i] == "import" and i + 1 < len(toks) and toks[i + 1] == "static"
            j = i + 1 + static
            k = toks.index(";", j) if ";" in toks[j:] else len(toks)
            name = "".join(toks[j:k])
            if toks[i] == "package":
                pkg = name
            elif static and "." in name:
                owner, member = name.rsplit(".", 1)
                if member == "*":
                    swild.append(owner)
                else:
                    smem[member] = owner
            elif name.endswith(".*"):
                wild.append(name[:-2])
            elif name:
                imports[name.rsplit(".", 1)[-1]] = name
            i = k
        i += 1
    return pkg, imports, wild, smem, swild


def _type_before(toks, end):
    """The type text that ends at `toks[end - 1]` (`a.b.T<...>[]`), without its type arguments, or None."""
    j = end
    while j >= 2 and toks[j - 1] == "]" and toks[j - 2] == "[":
        j -= 2
    if j >= 1 and toks[j - 1] in _CLOSE_ANGLE:
        j = _open_angle(toks, j - 1)
    if j < 1 or not _is_id(toks[j - 1]) or toks[j - 1] in _NOT_A_TYPE:
        return None
    k = j - 1
    while k >= 2 and toks[k - 1] == "." and _is_id(toks[k - 2]):
        k -= 2
    if k >= 1 and toks[k - 1] in (".", "::"):
        return None
    return "".join(toks[k:j])


def declared_types(toks):
    """{name: type} of the variables declared in `toks` (parameters, locals, fields, `var x = new T(`), in order."""
    out = {}
    for i in range(1, len(toks) - 1):
        t = toks[i]
        if not _is_id(t) or t in _NOT_A_TYPE or toks[i + 1] not in ("=", ";", ":", ",", ")"):
            continue
        typ = _type_before(toks, i)
        if typ is None:
            continue
        if typ == "var" and toks[i + 1] == "=" and i + 3 < len(toks) and toks[i + 2] == "new":
            j, parts = i + 3, [toks[i + 3]]
            while j + 2 < len(toks) and toks[j + 1] == ".":
                parts.append(toks[j + 2])
                j += 2
            typ = ".".join(parts)
        out.setdefault(t, typ)
    return out


def _class_span(toks, name):
    """(index of the type keyword, index of the body's `{`, index after its `}`) of type `name`, or None."""
    for k in range(len(toks) - 1):
        if toks[k] in _TYPE_DECL and toks[k + 1] == name and (k == 0 or toks[k - 1] not in (".", "@")):
            j = k + 2
            while j < len(toks) and toks[j] != "{":
                j = _close_angle(toks, j) if toks[j] == "<" else (_close(toks, j, "(", ")") if toks[j] == "(" else j + 1)
            if j < len(toks):
                return k, j, _close(toks, j, "{", "}")
    return None


def _supertypes(toks, k, body):
    """The names after `extends` and after `implements` in the type header toks[k:body] (type parameters'
    bounds and generic arguments skipped)."""
    out, j, on = [], k + 2, False
    while j < body:
        t = toks[j]
        if t == "<":
            j = _close_angle(toks, j)
            continue
        if t == "(":                                    # a record's components
            j = _close(toks, j, "(", ")")
            continue
        if t in ("extends", "implements"):
            on = True
        elif t == "permits":
            on = False
        elif on and _is_id(t):
            parts, m = [t], j
            while m + 2 < body and toks[m + 1] == "." and _is_id(toks[m + 2]):
                parts.append(toks[m + 2])
                m += 2
            out.append(".".join(parts))
            j = m + 1
            continue
        j += 1
    return out


def _types_in_file(toks):
    """Names of every type the file declares (nested and local ones included)."""
    return {toks[k + 1] for k in range(len(toks) - 1)
            if toks[k] in _TYPE_DECL and _is_id(toks[k + 1]) and (k == 0 or toks[k - 1] not in (".", "@"))}


def enclosing_type(toks, index):
    """Name of the innermost type whose body holds token `index`, or None."""
    best = None
    for k in range(len(toks) - 1):
        if toks[k] in _TYPE_DECL and _is_id(toks[k + 1]) and (k == 0 or toks[k - 1] not in (".", "@")):
            span = _class_span(toks[k:], toks[k + 1])
            if span and k + span[1] < index < k + span[2]:
                best = toks[k + 1]                      # later starts are nested deeper
    return best


def parse_class(src, name, path=""):
    """The members of type `name` declared in file `src`, or None when the file does not declare it."""
    offs = token_offsets(src)
    toks = [t for t, _, _ in offs]
    span = _class_span(toks, name)
    if span is None:
        return None
    k, open_, close = span
    pkg, imports, wild, smem, swild = _header(toks)
    supers = _supertypes(toks, k, open_)
    extends = None
    head = toks[k:open_]
    if "extends" in head and toks[k] != "interface":
        extends = supers[0] if supers else None
    info = ClassInfo(f"{pkg}.{name}" if pkg else name, name, path, pkg, imports, wild, smem, swild, extends,
                     supers=supers, kind=toks[k], type_params=_type_parameters(toks, k + 2),
                     file_types=_types_in_file(toks), toks=toks)

    def text(s, e):
        return src[src.rfind("\n", 0, offs[s][1]) + 1:offs[e - 1][2]]

    i = start = open_ + 1
    while i < close - 1:
        t = toks[i]
        if t == "@":
            i = _skip_annotation(toks, i)
        elif t == "(":
            i = _close(toks, i, "(", ")")
        elif t == "{":
            member = [x for x in _without_annotations(toks[start:i]) if x not in _MODIFIERS]
            j = _close(toks, i, "{", "}")
            if "=" in member:                           # an array initializer or anonymous class in a field
                i = j
                continue
            nested = any(x in ("class", "interface", "enum") for x in member) or (member and member[0] == "record")
            if not member:                              # `{ ... }` or `static { ... }`
                info.init_blocks.append(text(start, j))
            elif not nested and "(" in member and not (info.kind == "enum" and member[1:2] == ["("]):
                _method(info, toks, start, i, j, text)  # (not an enum constant with a body, `A(1) { ... }`)
            i = start = j
        elif t == ";":
            _field(info, toks, start, i, text)
            i = start = i + 1
        elif t == "}":
            i = start = i + 1
        else:
            i += 1
    return info


def _method(info, toks, s, body, end, text):
    """Record the method whose header is toks[s:body] and whose body is toks[body:end]."""
    j = s
    while j < body and (toks[j] == "@" or toks[j] in _MODIFIERS):
        j = _skip_annotation(toks, j) if toks[j] == "@" else j + 1
    tparams = _type_parameters(toks, j)
    p = next((x for x in range(j, body) if toks[x] == "("), None)
    if p is None or p == 0 or not _is_id(toks[p - 1]):
        return
    params = toks[p + 1:_close(toks, p, "(", ")") - 1]
    groups = _groups(params)
    info.methods.append(Method(
        name=toks[p - 1], arity=len(groups), varargs=bool(groups) and "..." in groups[-1],
        annotations=_annotations(toks, s, j), cls=info.fq, path=info.path, code=text(s, end),
        params=declared_types(params + [")"]), body=(body, end), constructor=toks[p - 1] == info.name,
        returns=_type_before(toks, p - 1), type_params=tparams, info=info))


def _field(info, toks, s, e, text):
    """Record the field declaration toks[s:e] (`;` excluded); abstract methods and enum constants are ignored."""
    j = s
    while j < e and (toks[j] == "@" or toks[j] in _MODIFIERS):
        j = _skip_annotation(toks, j) if toks[j] == "@" else j + 1
    decl = toks[j:e]
    if not decl or decl[0] in ("package", "import"):
        return
    if "(" in decl and ("=" not in decl or decl.index("(") < decl.index("=")):
        p = decl.index("(")                             # an abstract or interface method, or an enum constant
        if p and _is_id(decl[p - 1]) and _type_before(decl, p - 1):
            info.abstract.append((decl[p - 1], len(_groups(decl[p + 1:_close(decl, p, "(", ")") - 1]))))
        return
    typ = None
    for gi, g in enumerate(_groups(decl)):
        n = g.index("=") if "=" in g else len(g)
        if n and _is_id(g[n - 1]):
            if gi == 0:
                typ = _type_before(g, n - 1)
            if typ is not None:
                info.fields.setdefault(g[n - 1], typ)
    if typ is not None and "=" in decl:
        info.field_inits.append(text(s, e + 1))


# ---------------------------------------------------------------- calls

@dataclass
class Call:
    name: str
    arity: int
    receiver: str           # "" (unqualified), "this", "super", a name or dotted name, "this.<field>",
                            # "new <Type>" (`new T(...).m(`), '"' (a string literal), or "?" (an expression)
    index: int              # token index in the file
    on_call: int = None     # for `f(...).m(...)`: the token index of `f`, whose result `m` is called on


def _drop_type_arguments(args):
    """Argument tokens without the type arguments of `new Foo<A, B>(` and `Util.<A, B>m(`."""
    out, i = [], 0
    while i < len(args):
        if args[i] == "<" and i > 0 and (_is_id(args[i - 1]) or args[i - 1] == "."):
            j = _close_angle(args, i)
            if args[i - 1] == "." or (j < len(args) and args[j] in ("(", "{", "[")):
                i = j
                continue
        out.append(args[i])
        i += 1
    return out


def _constructed(toks, k, s):
    """For the `(` at `toks[k]`: the type `T` when the parenthesis follows `new T` or `new a.T<...>`, else None."""
    j = k - 1
    if j > s and toks[j] in _CLOSE_ANGLE:
        j = _open_angle(toks, j) - 1
    if j <= s or not _is_id(toks[j]):
        return None
    parts, m = [toks[j]], j
    while m >= 2 and toks[m - 1] == "." and _is_id(toks[m - 2]):
        parts.insert(0, toks[m - 2])
        m -= 2
    return ".".join(parts) if m >= 1 and toks[m - 1] == "new" else None


def calls_in(toks, s, e):
    """Method calls in toks[s:e], in order."""
    out = []
    for i in range(s, e - 1):
        t = toks[i]
        if not _is_id(t) or toks[i + 1] != "(" or t in _KEYWORDS:
            continue
        prev = toks[i - 1] if i > 0 else ""
        if prev in ("new", "::", "@") or (prev == "." and i >= 2 and toks[i - 2] == "@"):
            continue
        close = _close(toks, i + 1, "(", ")")
        if (_is_id(prev) and prev not in _KEYWORDS) or prev == "]" or (close < len(toks) and toks[close] in ("{", "throws")):
            continue                                    # a declaration (in an anonymous or local class)
        if prev == "." and _constructed(toks, i + 1, s):
            continue                                    # `new a.b.C(`: a constructor
        r_at = i - 2
        if prev == ">":                                 # a generic method call `Util.<T>m(`
            k = _open_angle(toks, i - 1)
            if k >= 1 and toks[k] == "<" and toks[k - 1] == ".":
                prev, r_at = ".", k - 2
            else:
                prev = ""                               # `a > m(...)`: a comparison
        args = toks[i + 2:close - 1]
        arity = len(_groups(_drop_type_arguments(args), angles=False))
        receiver, on_call = "", None
        if prev == ".":
            r = toks[r_at] if r_at >= 0 else ""
            before = toks[r_at - 1] if r_at >= 1 else ""
            if r in ("this", "super") and before != ".":
                receiver = r
            elif r.startswith('"'):
                receiver = '"'
            elif not _is_id(r):
                receiver = "?"
                if r == ")":                            # `f(...).m(...)` or `new T(...).m(...)`
                    k = r_at
                    depth = 0
                    while k > s:
                        depth += toks[k] == ")"
                        depth -= toks[k] == "("
                        if depth == 0:
                            break
                        k -= 1
                    built = _constructed(toks, k, s) if k > s else None
                    if built:
                        receiver = f"new {built}"
                    elif k > s and _is_id(toks[k - 1]) and toks[k - 1] not in _KEYWORDS:
                        on_call = k - 1
            elif before != ".":
                receiver = r
            elif r_at >= 2 and toks[r_at - 2] == "this" and (r_at < 3 or toks[r_at - 3] != "."):
                receiver = f"this.{r}"
            else:
                chain, k = [r], r_at
                while k >= 2 and toks[k - 1] == "." and _is_id(toks[k - 2]):
                    chain.insert(0, toks[k - 2])
                    k -= 2
                receiver = "?" if k >= 1 and toks[k - 1] in (")", "]", ".") else ".".join(chain)
        out.append(Call(t, arity, receiver, i, on_call))
    return out


# ---------------------------------------------------------------- resolution

class Resolver:
    """Resolve the calls of one test against one repository at one commit.

    `files(fq)` gives the repository paths of class `fq` (empty: not in the repository) and `read(path)` a
    file's source; both come from the caller (a git tree in `scripts/context.py`, a dict in the tests)."""

    def __init__(self, files, read):
        self.files, self.read = files, read
        self._classes = {}
        self._in_file = {}                              # "path#Name" -> (path, Name) for types inside a file

    def load(self, fq):
        """ClassInfo of repository type `fq` (the first of its files that declares it), or None. `fq` may also be
        a "path#Name" key from `type_fq` for a type declared inside another type's file."""
        if fq not in self._classes:
            if fq in self._in_file:
                path, name = self._in_file[fq]
                self._classes[fq] = parse_class(self.read(path), name, path)
            else:
                name = fq.rsplit(".", 1)[-1]
                self._classes[fq] = next((c for c in (parse_class(self.read(p), name, p) for p in self.files(fq))
                                          if c), None)
        return self._classes[fq]

    def _dotted(self, fq):
        """(key, in the repository?) of a fully qualified name, a nested type (`a.Outer.Inner`) included: the
        longest prefix with a repository file is the outer class, and the last name is looked up in its file."""
        if self.files(fq):
            return fq, True
        parts = fq.split(".")
        for n in range(len(parts) - 1, 0, -1):
            paths = self.files(".".join(parts[:n]))
            if paths:
                key = f"{paths[0]}#{parts[-1]}"
                self._in_file[key] = (paths[0], parts[-1])
                return key, True
        return fq, False

    def type_fq(self, cls, typ):
        """(key, in the repository?) of type `typ` as written in class `cls`'s file, by Java's scoping: a type
        the file declares (a nested class), then a single-type import (which shadows the package), the
        package, the wildcard imports. `var` and type variables are unknown: (None, None)."""
        if not typ:
            return None, False
        base = typ.split("<")[0].replace("[]", "").replace("...", "")
        if base in _PRIMITIVES:
            return base, False
        if base == "var" or base in cls.type_params:
            return None, None
        head, _, rest = base.partition(".")
        last = base.rsplit(".", 1)[-1]
        if last in cls.file_types and last != cls.name and (base == last or head in cls.file_types):
            key = f"{cls.path}#{last}"
            self._in_file[key] = (cls.path, last)
            return key, True
        if head in cls.imports:
            return self._dotted(cls.imports[head] + (f".{rest}" if rest else ""))
        if rest:
            fq, inside = self._dotted(base)
            if inside:
                return fq, True
        for p in [cls.package] + list(cls.wildcards):
            fq, inside = self._dotted(f"{p}.{base}" if p else base)
            if inside:
                return fq, True
        return base, False

    def chain(self, cls):
        """(`cls` and its supertypes in the repository, breadth first, up to MAX_SUPER levels; does any supertype
        lie outside the repository?)"""
        out, level, seen, external = [cls], [cls], {id(cls)}, False
        for _ in range(MAX_SUPER):
            nxt = []
            for c in level:
                for s in c.supers:
                    fq, inside = self.type_fq(c, s)
                    sup = self.load(fq) if inside else None
                    if sup is None:
                        external = True
                    elif id(sup) not in seen:
                        seen.add(id(sup))
                        nxt.append(sup)
            out += nxt
            level = nxt
            if not level:
                break
        return out, external

    @staticmethod
    def _match(classes, call, hierarchy=True):
        """Methods of `classes` (in order) taking `call`'s name and arity. In a `hierarchy` (a type and its
        supertypes) a method overridden by an earlier one is skipped."""
        out, sigs = [], set()
        for c in classes:
            for m in c.methods:
                if m.name == call.name and m.accepts(call.arity) and not m.constructor:
                    if hierarchy and m.signature in sigs:
                        continue
                    sigs.add(m.signature)
                    out.append(m)
        return out

    def referenced(self, cls, names):
        """Repository classes the file of `cls` names: its imports, same-package names, declared types."""
        seen, out = set(), []
        for n in list(cls.imports) + sorted(names):
            fq, inside = self.type_fq(cls, n)
            if inside and fq not in seen:
                seen.add(fq)
                c = self.load(fq)
                if c is not None:
                    out.append(c)
        return out

    def resolve(self, test_cls, method, owner=None):
        """Calls, callees and setup of `method`, declared in `owner` (default `test_cls`; a superclass when the
        test method is inherited). Each call: name, arity, receiver, kind (resolved / library / unresolved),
        rule, matches (class, path, name, arity, up to CAP) and cap_hit. `callees` holds the matched methods'
        code in call order, each once; `setup` the test class's setup methods."""
        owner = owner or test_cls
        toks = owner.toks
        s, e = method.body
        chain, external = self.chain(test_cls)
        fields = {}                                     # name -> (type, the class whose file declares it)
        for c in reversed(chain):
            fields.update({n: (t, c) for n, t in c.fields.items()})
        local = {**fields, **{n: (t, owner) for n, t in {**method.params, **declared_types(toks[s:e])}.items()}}
        outside_static = any(not self.files(o) for o in
                             list(owner.static_members.values()) + owner.static_wildcards)
        type_names = {t for t in toks if _is_id(t) and t[0].isupper()}
        calls, callees, seen, by_index = [], [], set(), {}
        for call in calls_in(toks, s + 1, e - 1):
            kind, matches, r = "unresolved", [], call.receiver
            inner = by_index.get(call.on_call)
            member = (call.name, call.arity)
            if r in ("", "this"):
                matches, rule = self._match(chain, call), "class and supertypes"
                if not matches and r == "":
                    holder = owner.static_members.get(call.name)
                    holders = [holder] if holder else owner.static_wildcards
                    repo = [c for c in (self.load(o) for o in holders if self.files(o)) if c]
                    matches = self._match([x for c in repo for x in self.chain(c)[0]], call)
                    rule = "static import"
                if not matches and (member in OBJECT_METHODS or (test_cls.kind == "enum" and member in ENUM_METHODS)):
                    kind, rule = "library", "java.lang.Object or enum member"
                elif not matches and (external or (r == "" and (
                        (owner.static_members.get(call.name) and not self.files(owner.static_members[call.name]))
                        or outside_static))):
                    kind, rule = "library", "inherited or statically imported from outside the repository"
            elif r == "super":
                matches, rule = self._match(chain[1:], call), "supertypes"
                if not matches and (external or member in OBJECT_METHODS):
                    kind, rule = "library", "supertype outside the repository"
            elif r == '"' or r.endswith(".class"):
                kind, rule = "library", "string literal or class literal receiver"
            elif inner is not None and inner[0] == "library":
                kind, rule = "library", "on the result of a library call"
            else:
                ctx, typ, rule = owner, None, "receiver's declared type"
                if inner is not None and inner[1]:      # on the result of a repository method: its return type
                    ret = inner[1][0]
                    typ, ctx, rule = ret.returns, inner[2], "callee's declared return type"
                    if typ in ret.type_params:
                        typ = None
                elif r.startswith("new "):
                    typ, rule = r[4:], "constructed type"
                elif r.startswith("this."):
                    typ, ctx = fields.get(r[5:], (None, owner))
                elif r == "?" or ("." in r and r.split(".")[0] in local):
                    typ = None                          # an expression or a field of a variable: type unknown
                elif r in local:
                    typ, ctx = local[r]
                elif "." in r and r.split(".")[0][0].isupper():
                    head, fname = r.split(".", 1)
                    t_fq, t_in = self.type_fq(owner, head)
                    holder = self.load(t_fq) if t_in else None
                    if holder is not None and fname in holder.fields:   # `T.FIELD.m(`: the field's type
                        typ, ctx, rule = holder.fields[fname], holder, "static field's declared type"
                    elif holder is not None and holder.kind == "enum" and "." not in fname:
                        typ, rule = head, "enum constant's type"       # `Mode.A.m(`: the enum itself
                    else:
                        typ = r                         # a nested or package-qualified type: a static call
                elif r[0].isupper() or "." in r:
                    typ = r                             # a type: a static call
                fq, inside = (None, None) if typ is None else self.type_fq(ctx, typ)
                if inside is None:                      # unknown type (`var`, a type variable): the name pool
                    typ = None
                if typ is not None:
                    target = self.load(fq) if inside else None
                    if target is not None:
                        tchain, t_external = self.chain(target)
                        matches = self._match(tchain, call)
                        if not matches and any(member in c.abstract for c in tchain):
                            rule = "abstract or interface method (no body)"
                        elif not matches and (member in OBJECT_METHODS or
                                              (target.kind == "enum" and member in ENUM_METHODS)):
                            kind, rule = "library", "java.lang.Object or enum member"
                        elif not matches and t_external:
                            kind, rule = "library", "inherited by the receiver's class from outside the repository"
                    else:
                        kind, rule = "library", "receiver type outside the repository"
                elif member in OBJECT_METHODS:
                    kind, rule = "library", "java.lang.Object member on an unknown receiver"
                else:
                    pool = self.referenced(owner, type_names | {str(v[0]) for v in local.values()})
                    matches, rule = self._match(pool, call, hierarchy=False), "name and arity in referenced classes"
            if matches:
                kind = "resolved"
            by_index[call.index] = (kind, matches, matches[0].info if matches else owner)
            cap_hit = len(matches) > CAP
            matches = matches[:CAP]
            calls.append({"name": call.name, "arity": call.arity, "receiver": r, "kind": kind, "rule": rule,
                          "n_matches": len(matches), "cap_hit": cap_hit,
                          "matches": [{"class": m.cls, "path": m.path, "name": m.name, "arity": m.arity}
                                      for m in matches]})
            for m in matches:
                if (m.path, m.cls, m.code) not in seen:
                    seen.add((m.path, m.cls, m.code))
                    callees.append(m.code)

        def is_setup(m):
            return bool(SETUP_ANNOTATIONS & set(m.annotations)) or (m.name == "setUp" and m.arity == 0)

        inherited = [m.code for c in chain[1:] for m in c.methods if is_setup(m)]
        return {"calls": calls, "callees": callees,
                "setup": [m.code for m in test_cls.methods if is_setup(m) and m is not method],
                "setup_inherited": inherited, "setup_in_superclasses": len(inherited),
                "field_inits": list(test_cls.field_inits), "init_blocks": list(test_cls.init_blocks)}
