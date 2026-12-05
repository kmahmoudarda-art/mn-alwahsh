# برمجة بايثون — every "ما ناتج الكود" answer is produced by actually running the snippet, so it cannot be wrong.
import io, contextlib
EASY, MEDIUM, HARD = [], [], []
def run(code):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): exec(code, {})
    return buf.getvalue().strip()
def C(tier, code, *wrong, pre="ما ناتج هذا الكود في بايثون؟ "):
    ans = run(code); assert ans not in wrong, (code, ans, wrong)
    tier.append((pre + code, [ans, *wrong]))
def Q(tier, q, correct, *wrong): tier.append((q, [correct, *wrong]))

# ───────────── EASY — concepts
Q(EASY, "ما الدالة المستخدمة لعرض نص على الشاشة في بايثون؟", "print", "input", "len", "type")
Q(EASY, "ما الدالة المستخدمة لقراءة مدخل من المستخدم؟", "input", "print", "range", "open")
Q(EASY, "ما الرمز الذي يبدأ به التعليق في بايثون؟", "#", "//", "/*", "--")
Q(EASY, "ما امتداد ملفات بايثون؟", ".py", ".java", ".cpp", ".js")
Q(EASY, "ما نوع البيانات للقيمة 5 في بايثون؟", "int", "str", "float", "bool")
Q(EASY, "ما نوع البيانات للقيمة 3.14 في بايثون؟", "float", "int", "str", "bool")
Q(EASY, "ما نوع البيانات للقيمة 'hello' في بايثون؟", "str", "int", "float", "list")
Q(EASY, "ما نوع البيانات للقيمة True في بايثون؟", "bool", "int", "str", "list")
Q(EASY, "ما نوع البيانات للقيمة [1, 2, 3] في بايثون؟", "list", "tuple", "dict", "set")
Q(EASY, "ما نوع البيانات للقيمة (1, 2, 3) في بايثون؟", "tuple", "list", "dict", "set")
Q(EASY, "ما نوع البيانات للقيمة {'a': 1} في بايثون؟", "dict", "list", "tuple", "str")
Q(EASY, "ما الكلمة المفتاحية لتعريف دالة في بايثون؟", "def", "function", "func", "define")
Q(EASY, "ما الكلمة المفتاحية للحلقة التكرارية على عناصر قائمة؟", "for", "loop", "repeat", "each")
Q(EASY, "ما الكلمة المفتاحية للشرط في بايثون؟", "if", "when", "check", "case")
Q(EASY, "ما الكلمة المفتاحية لإرجاع قيمة من دالة؟", "return", "back", "give", "out")
Q(EASY, "ما الكلمة المفتاحية لاستيراد مكتبة في بايثون؟", "import", "include", "using", "require")
Q(EASY, "ما الدالة التي تعيد طول قائمة أو نص؟", "len", "size", "count", "length")
Q(EASY, "ماذا يرمز العامل // في بايثون؟", "القسمة الصحيحة", "القسمة العادية", "باقي القسمة", "القوة")
Q(EASY, "ماذا يرمز العامل % في بايثون؟", "باقي القسمة", "القسمة العادية", "النسبة المئوية", "الضرب")
Q(EASY, "ماذا يرمز العامل ** في بايثون؟", "الأس", "الضرب", "القسمة", "الجذر")
Q(EASY, "ما العامل المستخدم للمقارنة بالتساوي؟", "==", "=", "===", ":=")
Q(EASY, "كيف تنشئ قائمة فارغة في بايثون؟", "[]", "{}", "()", "<>")
Q(EASY, "أي مما يلي لا يصلح اسماً لمتغير في بايثون؟", "2name", "name2", "_name", "my_name")
Q(EASY, "ما الدالة التي تضيف عنصراً إلى نهاية القائمة؟", "append", "add", "push", "insert")
Q(EASY, "كيف تُحدَّد الكتل البرمجية في بايثون؟", "بالمسافات البادئة", "بالأقواس المعقوفة", "بكلمة end", "بالفاصلة المنقوطة")
Q(EASY, "هل بايثون حساسة لحالة الأحرف الكبيرة والصغيرة؟", "نعم", "لا", "أحياناً", "فقط للمتغيرات")
Q(EASY, "ما الدالة التي تحوّل قيمة إلى عدد صحيح؟", "int", "str", "list", "len")
Q(EASY, "ما الدالة التي تعيد أكبر قيمة بين عدة قيم؟", "max", "min", "sum", "abs")
Q(EASY, "ما الدالة التي تعيد مجموع عناصر قائمة؟", "sum", "max", "len", "abs")
Q(EASY, "ما الدالة التي تنشئ سلسلة أعداد متتالية؟", "range", "list", "count", "order")

# ───────────── EASY — run the code
C(EASY, "print(2 + 3)", "23", "6", "1")
C(EASY, "print(10 - 4)", "14", "5", "40")
C(EASY, "print(3 * 4)", "7", "34", "1")
C(EASY, "print(10 / 2)", "5", "2.0", "20")
C(EASY, "print(7 // 2)", "3.5", "4", "2")
C(EASY, "print(7 % 3)", "2", "0", "3")
C(EASY, "print(2 ** 4)", "8", "6", "24")
C(EASY, "print('Hi' + '!')", "Hi !", "Hi", "!")
C(EASY, "print('ab' * 3)", "ab3", "aaabbb", "ab ab")
C(EASY, "print(len('python'))", "5", "7", "4")
C(EASY, "print('hello'.upper())", "hello", "Hello", "hELLO")
C(EASY, "print('PYTHON'.lower())", "PYTHON", "Python", "pYTHON")
C(EASY, "print(max(3, 9, 5))", "3", "5", "17")
C(EASY, "print(min(3, 9, 5))", "9", "5", "17")
C(EASY, "print(abs(-7))", "-7", "0", "14")
C(EASY, "print(len([1, 2, 3, 4]))", "3", "5", "10")
C(EASY, "print(10 > 5)", "False", "10", "None")
C(EASY, "print(bool(0))", "True", "0", "None")
C(EASY, "print(int('12') + 1)", "121", "12", "13.0")
C(EASY, "print(str(5) + '5')", "10", "5", "55.0")
C(EASY, "print([1, 2, 3][0])", "0", "2", "3")
C(EASY, "print('python'[0])", "n", "y", "python")
C(EASY, "print('python'[-1])", "p", "o", "python")
C(EASY, "x = 5; x += 2; print(x)", "5", "52", "10")
C(EASY, "print(sum([1, 2, 3]))", "123", "5", "3")
C(EASY, "print(list(range(3)))", "[1, 2, 3]", "[0, 1, 2, 3]", "[0, 1]")
C(EASY, "print(not True)", "True", "None", "0")
C(EASY, "print(type(5))", "<class 'str'>", "<class 'float'>", "<class 'bool'>")
C(EASY, "print(5 == 5.0)", "False", "None", "Error")
C(EASY, "print('a' in 'cat')", "False", "None", "cat")

# ───────────── MEDIUM — concepts
Q(MEDIUM, "أي أنواع البيانات التالية لا يمكن تعديل عناصره بعد إنشائه؟", "tuple", "list", "dict", "set")
Q(MEDIUM, "أي أنواع البيانات التالية لا يسمح بتكرار العناصر؟", "set", "list", "tuple", "str")
Q(MEDIUM, "أي مكتبة تُستخدم لتوليد أرقام عشوائية؟", "random", "math", "os", "sys")
Q(MEDIUM, "أي مكتبة تحوي الدوال الرياضية مثل sqrt؟", "math", "random", "time", "json")
Q(MEDIUM, "أي مكتبة تُستخدم للتعامل مع بيانات JSON؟", "json", "math", "time", "random")
Q(MEDIUM, "ما أداة تثبيت المكتبات في بايثون؟", "pip", "npm", "apt", "gem")
Q(MEDIUM, "ما المكتبة الأشهر لتحليل الجداول والبيانات؟", "pandas", "flask", "pygame", "turtle")
Q(MEDIUM, "أي مكتبة تشتهر بالمصفوفات العددية والعمليات الرياضية السريعة؟", "numpy", "flask", "pygame", "tkinter")
Q(MEDIUM, "ما اسم إطار الويب المكتوب بلغة بايثون؟", "Django", "Laravel", "Spring", "Rails")
Q(MEDIUM, "ما اسم إطار الويب الصغير الخفيف في بايثون؟", "Flask", "Express", "Laravel", "Spring")
Q(MEDIUM, "ما المكتبة الأشهر لرسم المخططات البيانية؟", "matplotlib", "flask", "django", "requests")
Q(MEDIUM, "ما المكتبة الأشهر لإرسال طلبات HTTP؟", "requests", "numpy", "turtle", "pygame")
Q(MEDIUM, "ما المكتبة المدمجة لإنشاء واجهات رسومية؟", "tkinter", "pygame", "numpy", "flask")
Q(MEDIUM, "ما الكلمة المفتاحية لالتقاط الأخطاء في بايثون؟", "except", "catch", "error", "handle")
Q(MEDIUM, "ما الكلمة المفتاحية لإنشاء صنف في بايثون؟", "class", "object", "struct", "type")
Q(MEDIUM, "ما الكلمة التي تنهي الحلقة فوراً؟", "break", "stop", "exit", "end")
Q(MEDIUM, "ما الكلمة التي تتخطى الدورة الحالية وتنتقل للتالية؟", "continue", "skip", "pass", "next")
Q(MEDIUM, "ما الكلمة التي تُستخدم كحشو لا يفعل شيئاً داخل كتلة فارغة؟", "pass", "skip", "none", "null")
Q(MEDIUM, "ما القيمة التي تمثل غياب القيمة في بايثون؟", "None", "null", "nil", "void")
Q(MEDIUM, "ما الكلمة المفتاحية لتعريف دالة مجهولة في سطر واحد؟", "lambda", "def", "anon", "func")
Q(MEDIUM, "ما رمز وضع فتح الملف للقراءة؟", "r", "w", "a", "x")
Q(MEDIUM, "ما رمز وضع فتح الملف للإضافة في نهايته؟", "a", "r", "w", "x")
Q(MEDIUM, "ما اسم الدالة الخاصة التي تُستدعى عند إنشاء كائن من صنف؟", "__init__", "__str__", "__len__", "__del__")
Q(MEDIUM, "ما الدالة التي تحوّل قائمة إلى مجموعة تحذف التكرار؟", "set", "list", "dict", "tuple")
Q(MEDIUM, "أي دالة تفتح ملفاً في بايثون؟", "open", "file", "read", "load")

# ───────────── MEDIUM — run the code
C(MEDIUM, "print('python'[1:4])", "pyt", "ytho", "yth o")
C(MEDIUM, "print([1, 2, 3, 4, 5][::2])", "[2, 4]", "[1, 2, 3]", "[1, 3, 5, 4]")
C(MEDIUM, "print('hello'[::-1])", "hello", "heo", "ohell")
C(MEDIUM, "a = [3, 1, 2]; a.sort(); print(a)", "[3, 1, 2]", "[3, 2, 1]", "[1, 3, 2]")
C(MEDIUM, "a = [1, 2]; a.extend([3]); print(a)", "[1, 2, [3]]", "[3, 1, 2]", "[1, 2]")
C(MEDIUM, "print([1, 2, 3].pop())", "1", "2", "[1, 2]")
C(MEDIUM, "print('a,b,c'.split(','))", "['a,b,c']", "[a, b, c]", "a b c")
C(MEDIUM, "print('-'.join(['a', 'b']))", "ab-", "-ab", "['a', 'b']")
C(MEDIUM, "print('  hi  '.strip())", "  hi", "hi  ", "h i")
C(MEDIUM, "print('hello'.replace('l', 'L'))", "heLlo", "hello", "Hello")
C(MEDIUM, "print('Hello'.count('l'))", "1", "3", "0")
C(MEDIUM, "print('hello'.find('l'))", "3", "1", "-1")
C(MEDIUM, "print(len({1, 2, 2, 3}))", "4", "2", "5")
C(MEDIUM, "print([x * 2 for x in range(3)])", "[2, 4, 6]", "[0, 1, 2]", "[0, 4, 6]")
C(MEDIUM, "print([x for x in range(6) if x % 2 == 0])", "[1, 3, 5]", "[0, 2, 4, 6]", "[2, 4, 6]")
C(MEDIUM, "d = {'a': 1}; d['b'] = 2; print(len(d))", "1", "3", "0")
C(MEDIUM, "print({'a': 1}.get('z', 0))", "None", "1", "z")
C(MEDIUM, "name = 'Ali'; print(f'Hi {name}')", "Hi name", "Hi {name}", "Hi, Ali.")
C(MEDIUM, "print(sorted([3, 1, 2], reverse=True))", "[1, 2, 3]", "[3, 1, 2]", "[2, 1, 3]")
C(MEDIUM, "print(any([0, 1]))", "False", "1", "None")
C(MEDIUM, "print(all([1, 0]))", "True", "1", "None")
C(MEDIUM, "print('5' + '5')", "10", "5", "55.0")
C(MEDIUM, "print('5' * 2)", "10", "7", "5 5")
C(MEDIUM, "print(7 / 2)", "3", "4", "3.0")
C(MEDIUM, "print(2 ** -1)", "-2", "2", "1.0")
C(MEDIUM, "print(bool(''))", "True", "0", "None")
C(MEDIUM, "print(len(str(12345)))", "12345", "4", "6")
C(MEDIUM, "print(type(3 / 1))", "<class 'int'>", "<class 'str'>", "<class 'bool'>")
C(MEDIUM, "print(list(zip([1, 2], ['a', 'b'])))", "[(1, 2), ('a', 'b')]", "[('a', 1), ('b', 2)]", "[1, 'a', 2, 'b']")
C(MEDIUM, "print(isinstance(5, int))", "False", "int", "None")
C(MEDIUM, "print((lambda x: x * 2)(4))", "4", "6", "x * 2")
C(MEDIUM, "print('abc' < 'abd')", "False", "None", "Error")
C(MEDIUM, "print(10 % 4 + 10 // 4)", "6", "2", "12")

# ───────────── HARD — concepts
Q(HARD, "من ابتكر لغة بايثون؟", "جيدو فان روسوم", "دينيس ريتشي", "جيمس جوسلنج", "بيارن ستروستروب")
Q(HARD, "في أي عام ظهر أول إصدار من بايثون؟", "1991", "1985", "1995", "2000")
Q(HARD, "ما المقصود بـ PEP 8 في عالم بايثون؟", "دليل أسلوب كتابة الكود", "مكتبة معالجة الصور الرقمية", "نظام إدارة الحزم البرمجية", "أداة اختبار الوحدات البرمجية")
Q(HARD, "ما الاختصار الذي يمنع تنفيذ أكثر من خيط في وقت واحد في CPython؟", "GIL", "CPU", "GPU", "RAM")
Q(HARD, "ما الآلية الأساسية لإدارة الذاكرة في بايثون؟", "عد المراجع", "التخصيص اليدوي", "مؤشرات الذاكرة", "الذاكرة الثابتة")
Q(HARD, "أي معامل يقارن هوية كائنين في الذاكرة؟", "is", "==", "!=", "in")
Q(HARD, "ما الكلمة المستخدمة لإنشاء مولّد (generator)؟", "yield", "return", "generate", "next")
Q(HARD, "ما الرمز الذي يبدأ به المُزيِّن (decorator) في بايثون؟", "@", "#", "$", "&")
Q(HARD, "أي وحدة مدمجة تُنشئ البيئات الافتراضية؟", "venv", "pytest", "flask", "numpy")
Q(HARD, "ما أداة الاختبار الأشهر في بايثون؟", "pytest", "flask", "numpy", "pygame")
Q(HARD, "ما متوسط زمن البحث عن عنصر في مجموعة set؟", "ثابت", "خطي", "لوغاريتمي", "تربيعي")
Q(HARD, "ما المكتبة الأشهر لتعلّم الآلة التقليدي في بايثون؟", "scikit-learn", "flask", "turtle", "tkinter")
Q(HARD, "ما المكتبة الشهيرة لبناء الشبكات العصبية التي طورتها شركة جوجل؟", "TensorFlow", "Pandas", "Flask", "Pygame")
Q(HARD, "ما المكتبة الشهيرة لبناء الشبكات العصبية التي طورتها شركة ميتا؟", "PyTorch", "NumPy", "Flask", "Pygame")
Q(HARD, "ما الدالة الخاصة التي تحدد النص الذي يظهر عند طباعة كائن؟", "__str__", "__init__", "__len__", "__del__")
Q(HARD, "ما اسم أسلوب البرمجة الذي يعتمد على الأصناف والكائنات؟", "البرمجة الكائنية", "البرمجة الخطية", "البرمجة الثنائية", "البرمجة الوظيفية")

# ───────────── HARD — run the code
C(HARD, "print(0.1 + 0.2 == 0.3)", "True", "None", "Error")
C(HARD, "print(round(2.5))", "3", "2.5", "2.0")
C(HARD, "print(-7 // 2)", "-3", "-3.5", "3")
C(HARD, "print(bool('0'))", "False", "0", "None")
C(HARD, "a = [1, 2]; b = a; b.append(3); print(a)", "[1, 2]", "[3]", "[1, 2, 3, 3]")
C(HARD, "x = [1, 2, 3]; y = x[:]; y.append(4); print(x)", "[1, 2, 3, 4]", "[4]", "[1, 2, 4]")
C(HARD, "print(type(None))", "<class 'bool'>", "<class 'int'>", "<class 'str'>")
C(HARD, "print(list(range(10, 0, -3)))", "[10, 7, 4]", "[10, 7, 4, 1, 0]", "[9, 6, 3]")
C(HARD, "print(sorted('banana'))", "['b', 'a', 'n']", "['n', 'n', 'b', 'a', 'a', 'a']", "['a', 'b', 'n', 'a', 'n', 'a']")
C(HARD, "print({1, 2, 3} & {2, 3, 4})", "{1, 2, 3, 4}", "{1, 4}", "{2}")
C(HARD, "print({1, 2} | {2, 3})", "{2}", "{1, 3}", "{1, 2, 2, 3}")
C(HARD, "print('a-b-c'.split('-')[1])", "a", "c", "b-c")
C(HARD, "print(3 in {1: 'a', 3: 'b'})", "False", "b", "None")
C(HARD, "print(10 // 3 * 3 + 10 % 3)", "9", "1", "12")
C(HARD, "print((1, 2, 3)[1:])", "(1, 2)", "[2, 3]", "(1, 2, 3)")
C(HARD, "print(int(-7.9))", "-8", "7", "-7.9")
C(HARD, "print(2 ** 3 ** 2)", "64", "36", "256")
C(HARD, "print(not 0 == 1)", "False", "0", "None")
C(HARD, "print(True + True)", "True", "1", "TrueTrue")
C(HARD, "print([0] * 3)", "[3]", "[0, 3]", "[0, 0, 0, 0]")
C(HARD, "print(any([]), all([]))", "True False", "True True", "False False")
C(HARD, "print(list(map(lambda x: x * x, [1, 2, 3])))", "[1, 2, 3]", "[2, 4, 6]", "[1, 8, 27]")
C(HARD, "print(list(filter(lambda x: x > 1, [1, 2, 3])))", "[1]", "[1, 2, 3]", "[3]")
C(HARD, "print(sum(range(1, 5)))", "15", "6", "9")
C(HARD, "print(max('apple', 'banana'))", "apple", "banana apple", "5")
C(HARD, "print(len(set('hello')))", "5", "3", "2")
C(HARD, "print('hello world'.title())", "Hello world", "HELLO WORLD", "hello World")
C(HARD, "print(divmod(17, 5))", "(2, 3)", "(3.4, 2)", "[3, 2]")
C(HARD, "print(bin(5))", "101", "0b11", "0x5")
C(HARD, "print(hex(255))", "ff", "0xf", "0b11111111")
C(HARD, "print(int('101', 2))", "101", "6", "7")
C(HARD, "print(ord('A'))", "A", "97", "1")
C(HARD, "print(chr(97))", "97", "A", "b")
C(HARD, "print([i * i for i in range(4)])", "[1, 4, 9, 16]", "[0, 2, 4, 6]", "[0, 1, 4, 8]")
C(HARD, "print(sorted([3, 1, 2], key=lambda x: -x))", "[1, 2, 3]", "[3, 1, 2]", "[2, 3, 1]")
C(HARD, "print({**{'a': 1}, 'b': 2})", "{'a': 1}", "{'b': 2, 'a': 1, 'c': 3}", "[('a', 1), ('b', 2)]")
C(HARD, "print(isinstance(True, int))", "False", "bool", "None")
C(HARD, "print(len({'a': 1, 'b': 2}.keys()))", "1", "3", "4")
C(HARD, "print(next(iter([7, 8])))", "8", "[7, 8]", "None")

# ───────────── extra batch (answers computed by running the code)
_X = [
 (EASY, [
  ("print(2 + 3 * 4)", "20", "10", "24"), ("print(10 // 3)", "4", "1", "3.5"), ("print(len('hello'))", "4", "6", "10"),
  ("print('ab' + 'cd')", "ab cd", "abdc", "acbd"), ("print(7 % 2)", "3", "0", "2"), ("print(3 * 'a')", "a3", "3a", "aa"),
  ("print(10 - 2 * 3)", "24", "16", "6"), ("print(2 ** 3)", "6", "9", "5"), ("print(9 / 3)", "3", "93", "0.3"),
  ("print(int('7') + 1)", "71", "7", "9"), ("print(abs(-4))", "-4", "0", "44"), ("print('A'.lower())", "A", "1", "aa"),
 ]),
 (MEDIUM, [
  ("print(max([3, 9, 2, 7]))", "3", "7", "21"), ("print(min('b', 'a', 'c'))", "b", "c", "abc"),
  ("print(len({'a': 1, 'b': 2}))", "1", "3", "4"), ("print(abs(-5) + abs(5))", "0", "5", "-10"),
  ("print(bool(0))", "True", "0", "None"), ("print(bool(''))", "True", "None", "0"),
  ("print(type(5 / 2).__name__)", "int", "str", "double"), ("print(len([[1, 2], [3, 4], [5]]))", "5", "2", "6"),
  ("print('hello'[-1])", "h", "l", "e"), ("print('hello'[1])", "h", "l", "o"), ("print(len('hello world'))", "10", "12", "9"),
  ("print('banana'.count('a'))", "2", "4", "1"), ("print('a-b-c'.count('-'))", "3", "1", "0"),
  ("print(int('12') + int('8'))", "128", "18", "21"), ("print('12' + '8')", "20", "18", "96"),
  ("print(float(3))", "3", "0.3", "30"), ("print([1, 2, 3].index(3))", "3", "1", "0"), ("print(len(''))", "1", "-1", "None"),
  ("print(5 > 3 and 2 > 4)", "True", "None", "0"), ("print(not 0)", "False", "0", "None"), ("print(10 / 4)", "2", "2.0", "3"),
  ("print(2 ** 10)", "20", "100", "512"), ("print(17 % 5)", "3", "12", "1"), ("print(ord('A'))", "97", "64", "66"),
  ("print('Hello'.swapcase())", "Hello", "HELLO", "hello"), ("print('hello'.capitalize())", "HELLO", "hello", "hELLO"),
  ("print(4 in [1, 2, 3, 4])", "False", "None", "4"), ("print(round(3.6))", "3", "3.6", "5"), ("print(round(3.4))", "4", "3.4", "2"),
  ("print(type(()).__name__)", "list", "dict", "set"), ("print(type([]).__name__)", "tuple", "dict", "set"),
  ("print(sum([0.5, 0.5]))", "1", "0.5", "2"), ("print(len([None, None]))", "0", "1", "3"),
 ]),
 (HARD, [
  ("print(len(set([1, 2, 2, 3, 3, 3])))", "6", "2", "4"), ("print(sum(range(1, 11)))", "45", "66", "56"),
  ("print(7 // 2 * 2 + 7 % 2)", "6", "8", "9"), ("print(2 ** 3 ** 2)", "64", "256", "128"),
  ("print(len('python'[1:4]))", "4", "2", "5"), ("print('abc' * 2)", "abc", "aabbcc", "abcab"),
  ("x = 5; x += 3; x *= 2; print(x)", "13", "11", "10"), ("x = 10; x -= 4; x //= 2; print(x)", "6", "2", "4"),
  ("print(sum([i for i in range(10) if i % 2 == 0]))", "25", "45", "10"), ("print([i * i for i in range(4)][-1])", "16", "4", "3"),
  ("print('banana'.index('n'))", "3", "1", "4"), ("print(list(range(5))[-2])", "2", "4", "1"),
  ("print(len(list(range(2, 10, 2))))", "5", "8", "3"), ("print(sorted([3, 1, 2])[0])", "3", "2", "0"),
  ("print(5 > 3 or 2 > 4)", "False", "None", "0"), ("print(len(str(2 ** 10)))", "10", "3", "5"),
  ("def f(x): return x * 2\nprint(f(f(3)))", "6", "9", "18"), ("def f(a, b=2): return a ** b\nprint(f(3))", "6", "8", "5"),
  ("def g(n): return 1 if n <= 1 else n * g(n - 1)\nprint(g(5))", "24", "25", "720"),
  ("d = {'a': 1}; d['b'] = 2; print(len(d))", "1", "3", "0"), ("s = {1, 2}; s.add(2); print(len(s))", "3", "1", "4"),
  ("l = [1, 2, 3]; l.pop(); print(len(l))", "3", "1", "0"), ("l = [3, 1, 2]; l.sort(); print(l[0])", "3", "2", "0"),
  ("l = [1, 2, 3]; l.reverse(); print(l[0])", "1", "2", "0"), ("t = 0\nfor i in range(4): t += i\nprint(t)", "10", "4", "3"),
  ("print(len(range(0, 20, 5)))", "5", "3", "20"), ("print(any([0, 0, 1]))", "False", "None", "0"),
  ("print(all([1, 1, 0]))", "True", "None", "0"), ("print(int(True) + int(True))", "1", "0", "3"),
  ("print(chr(ord('a') + 1))", "a", "c", "98"), ("print('abc'.upper().lower())", "ABC", "Abc", "cba"),
  ("print(len(dict.fromkeys([1, 1, 2])))", "3", "1", "0"), ("print(divmod(17, 5))", "(2, 3)", "(3, 3)", "(5, 2)"),
  ("print(pow(2, 5, 7))", "32", "5", "2"), ("print(abs(-3.5))", "-3.5", "3", "4"), ("print(type(None).__name__)", "None", "null", "void"),
  ("print(len('مرحبا'))", "4", "6", "1"), ("print(type({}).__name__)", "set", "list", "tuple"),
  ("print(3 == 3.0)", "False", "None", "0"), ("print(int(3.99))", "4", "3.9", "0"), ("print('a b c'.split()[1])", "a", "c", "ab"),
 ]),
]
for _t, _lst in _X:
    for _code, *_w in _lst:
        _ans = run(_code)
        # first two entries in each tuple were typed as sample wrongs; rebuild wrongs so they never contain the true answer
        _pool = [x for x in _w if x != _ans]
        _fill = [x for x in ["0", "1", "2", "3", "4", "5", "6", "7", "9", "10", "12", "15", "False", "True", "None", "a", "b", "c"]
                 if x != _ans and x not in _pool and x not in _code.replace("print(", "")[:0]]
        while len(_pool) < 3: _pool.append(_fill.pop(0))
        _t.append(("ما ناتج هذا الكود في بايثون؟ " + _code, [_ans, *_pool[:3]]))
