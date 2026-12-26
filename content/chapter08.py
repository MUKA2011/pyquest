"""Chapter 8 — 函数工坊 · 函数 (10 levels).

Levels 71-80.  Authored with content._common helpers so the editor always starts
empty and the schema stays aligned with tools/build_content.py.
"""
from content._common import L, a

LEVELS = [
    L(
        8,
        1,
        "函数初体验：def 与 return",
        "定义 greet(name)，用参数接收名字并用 return 返回问候语",
        1,
        ["def", "参数", "return"],
        lesson=r"""## 把一段逻辑装进函数

用 `def` 定义函数，用 `return` 返回结果。函数不会自己运行，需要调用时才执行：

```python
def wrap(text, mark):
    return mark + text + mark

result = wrap("小鱼", "*")
print(result)      # *小鱼*
```

- `def 函数名(参数列表):` 后面是冒号，函数体要缩进。
- 参数是函数内部的变量，每次调用可以传入不同的值。
- `return` 把结果交回给调用者；没有 `return` 的函数会返回 `None`。
- 定义函数后，用 `函数名(参数)` 调用它；本题的判题会自动调用你定义的函数。
""",
        task=r"""请定义一个函数 `greet(name)`：

- 参数 `name` 是名字（字符串）。
- 函数用 `return` 返回字符串：`你好，<name>！`，其中逗号和感叹号都是中文标点。

例如 `greet("阿星")` 应返回 `你好，阿星！`。本题只需要**定义函数**；判题会直接调用它检查返回值，你可以自己写 `print(greet("测试"))` 验证。""",
        solution=r"""def greet(name):
    return f"你好，{name}！"
""",
        hints=[
            "用 `def greet(name):` 开头，函数体里用 `return` 返回结果，而不是用 `print()`。",
            '返回的字符串可以用 f-string 写：`return f"你好，{name}！"`；也可以把 `"你好，"`、`name` 和 `"！"` 用 `+` 拼起来。',
            "检查三处：函数名是 `greet`、参数名是 `name`、返回的是字符串而不是 `None`；`！` 是中文感叹号，`{name}` 两边是英文花括号。",
        ],
        tests=[
            a("中文名字", 'assert greet("小满") == "你好，小满！"'),
            a("英文名字", 'assert greet("Ada") == "你好，Ada！"'),
            a("带空格的名字", 'assert greet("Py 学员") == "你好，Py 学员！"'),
        ],
    ),
    L(
        8,
        2,
        "双份礼物：返回多个值",
        "定义 min_max(numbers)，同时返回最小值与最大值",
        1,
        ["多返回值", "元组", "min()", "max()"],
        lesson=r"""## 一个 return，交出多个结果

在 `return` 后面写多个用逗号隔开的值，Python 会把它们打包成一个元组：

```python
def label_and_score(count, rate):
    return count, rate * count

label, score = label_and_score(4, 2.5)
print(label, score)            # 4 10.0
print(label_and_score(2, 3))   # (2, 6)
```

- `return a, b` 等价于 `return (a, b)`；调用后得到的是一个元组。
- 可以用解包接收：`x, y = 函数()`。
- 元组也可以用下标访问：`result[0]`、`result[1]`。
- 内置的 `min()`、`max()` 可以分别求最小值和最大值。
""",
        task=r"""请定义函数 `min_max(numbers)`：

- 参数 `numbers` 是非空列表（里面是整数）。
- 用 `min()` 和 `max()` 找出最小值和最大值。
- 返回一个元组 `(最小值, 最大值)`，顺序不能反。

例如 `min_max([5, 2, 9])` 应返回 `(2, 9)`。只需要定义函数。""",
        solution=r"""def min_max(numbers):
    return min(numbers), max(numbers)
""",
        hints=[
            "先用 `min()` 和 `max()` 分别取出两个结果，再用一个 `return` 同时交出去。",
            "把多个值写成 `return 最小值, 最大值`；不要写两个 `return`，否则第二个永远不会执行。",
            "检查结果顺序是小在前、大在后；每个测试都会传入非空列表，不用处理空列表。",
        ],
        tests=[
            a("乱序列表", "assert min_max([3, 1, 4, 1, 5]) == (1, 5)"),
            a("只有一个元素", "assert min_max([7]) == (7, 7)"),
            a("含负数", "assert min_max([-2, -9, 0, 4]) == (-9, 4)"),
            a(
                "解包结果",
                """
                low, high = min_max([6, 2, 9])
                assert low == 2 and high == 9
                """,
            ),
        ],
    ),
    L(
        8,
        3,
        "默认参数：宠物名片",
        "给 describe_pet 的后两个参数设置默认值，并支持关键字参数",
        2,
        ["默认参数", "关键字参数", "def"],
        lesson=r"""## 参数也可以有“后备方案”

定义函数时，可以在参数后面写 `=` 和默认值。调用时如果没有传入这个参数，就使用默认值：

```python
def line(length=5, char="-"):
    return char * length

print(line())          # -----
print(line(3, "*"))    # ***
print(line(char="="))  # =====
```

- 有默认值的参数要放在没有默认值的参数后面。
- 调用时可以用 `名字=值` 的形式指定参数，这叫关键字参数；关键字的顺序不影响结果。
- 默认参数只在定义函数时计算一次，初学阶段不要用列表、字典等可变对象当默认值。
""",
        task=r"""请定义函数 `describe_pet(name, kind="猫", age=1)`：

- `name` 是名字（字符串）。
- `kind` 是种类，默认 `"猫"`。
- `age` 是年龄，默认 `1`。
- 返回字符串：`<name>是一只<age>岁的<kind>。`

例如 `describe_pet("豆豆", "狗", 2)` 应返回 `豆豆是一只2岁的狗。`。本题只需要定义函数。""",
        solution=r"""def describe_pet(name, kind="猫", age=1):
    return f"{name}是一只{age}岁的{kind}。"
""",
        hints=[
            "三个参数里后两个有默认值；调用时不传就用默认值，传了就使用传入的值。最后用 `return` 返回句子。",
            "默认参数写成 `参数=默认值`，并放在普通参数后面；句子用 f-string，把 `name`、`age`、`kind` 三个变量按题目顺序放入。",
            '检查默认值是 `"猫"` 和 `1`；用关键字调用时 `age=4, kind="狗"` 的书写顺序不影响结果；返回字符串，不要用 print。',
        ],
        tests=[
            a("全部使用默认值", 'assert describe_pet("团子") == "团子是一只1岁的猫。"'),
            a("传入种类", 'assert describe_pet("旺财", "狗") == "旺财是一只1岁的狗。"'),
            a("传入全部参数", 'assert describe_pet("小美", "仓鼠", 2) == "小美是一只2岁的仓鼠。"'),
            a(
                "使用关键字参数",
                'assert describe_pet("老黄", age=4, kind="狗") == "老黄是一只4岁的狗。"',
            ),
        ],
    ),
    L(
        8,
        4,
        "可变参数：加餐不限量",
        "定义 product(*numbers)，用 *args 收集任意多个数字",
        2,
        ["*args", "可变参数", "循环"],
        lesson=r"""## 不知道会来几个参数？

在参数名前加一个 `*`，可以接收任意多个位置参数，它们会被打包成一个元组：

```python
def collect(*items):
    print(items)             # ('铅笔', '本子', '尺子')
    return len(items)

count = collect("铅笔", "本子", "尺子")
print(count)                 # 3
```

- `*items` 在函数里是一个元组；可以用 `for` 遍历，也可以使用 `sum()`、`len()` 等。
- 没有传入任何参数时，`items` 是空元组，循环会一次也不执行。
- 有多个参数时，带 `*` 的参数通常放在普通参数后面。
- 元组不能被修改，但可以把计算结果存进别的变量再返回。
""",
        task=r"""请定义函数 `product(*numbers)`：

- 接收任意多个数字（可以是整数或浮点数，也可以是 0 个）。
- 返回所有数字的乘积。
- 如果没有任何参数，返回 `1`（乘法的“单位元”）。

例如 `product(2, 3, 4)` 应返回 `24`，`product()` 应返回 `1`。只需要定义函数。""",
        solution=r"""def product(*numbers):
    result = 1
    for number in numbers:
        result *= number
    return result
""",
        hints=[
            "参数前的 `*` 会把多个位置参数收集成一个元组；用 `for` 遍历它，逐个相乘，最后返回结果。",
            "可以先设一个结果变量为 `1`，循环里做乘法；空元组时循环一次也不执行，结果正好还是 `1`。",
            "检查：函数名是 `product`，参数写成 `*numbers`；不要在循环里 `return`，否则只算到第一个数；结果要 return 出来。",
        ],
        tests=[
            a("没有参数", "assert product() == 1"),
            a("一个参数", "assert product(5) == 5"),
            a("多个整数", "assert product(2, 3, 4) == 24"),
            a("负数与浮点数", "assert product(-2, 4, 0.5) == -4.0"),
            a("五个参数", "assert product(1, 2, 3, 4, 5) == 120"),
        ],
    ),
    L(
        8,
        5,
        "关键字参数：自由属性",
        "定义 make_tag(name, **attrs)，按属性名排序生成标签字符串",
        2,
        ["**kwargs", "字典", "sorted", "字符串拼接"],
        lesson=r"""## 把“名字=值”收进字典

在参数名前加两个星号 `**`，可以接收任意多个关键字参数，并放进一个字典：

```python
def show_settings(**options):
    for key in sorted(options):
        print(key, "=", options[key])

show_settings(theme="dark", size=12)
# size = 12
# theme = dark
```

- `options` 在函数里是一个普通字典，可以用 `options[key]` 取值。
- 调用时用 `名字=值` 传参；也可以用 `**某个字典` 展开传入。
- 如果要做确定的输出，字典的遍历顺序最好用 `sorted()` 明确下来。
- `*args` 收集位置参数，`**kwargs` 收集关键字参数；两者可以同时出现，但位置参数在前。
""",
        task=r"""请定义函数 `make_tag(name, **attrs)`：

- `name` 是标签名（字符串）。
- `attrs` 收集所有关键字参数，例如 `size=3`、`color="red"`。
- 没有关键字参数时，返回 `<name>`，例如 `make_tag("br")` 返回 `<br>`。
- 有关键字参数时，返回 `<name 属性...>`：
  - 每个属性写成 `键="值"`，值用 `str()` 转换；
  - 属性按**键的字母顺序**排列，属性之间用一个空格分隔；
  - 不输出闭合标签。
- 返回字符串，不输出任何内容。

例如 `make_tag("a", href="/home", target="_blank")` 应返回 `<a href="/home" target="_blank">`（`href` 排在 `target` 前面）。只需要定义函数。""",
        solution=r"""def make_tag(name, **attrs):
    if not attrs:
        return f"<{name}>"
    parts = [f'{key}="{value}"' for key, value in sorted(attrs.items())]
    return "<" + name + " " + " ".join(parts) + ">"
""",
        hints=[
            "用 `**attrs` 收集关键字参数。字典为空时直接返回只有标签名的形式；否则把每对键值格式化，按 key 排序后拼接。",
            '语法：`sorted(attrs.items())` 会按键排序并给出 `(key, value)` 对；每个属性写成 `键="值"`（值先用 str() 转换）；多个属性用 `" ".join(...)` 连接。',
            "检查：`attrs` 为空时不要多出空格；属性之间只有一个空格；结果以 `>` 结尾，没有 `/`；属性按键升序排列。",
        ],
        tests=[
            a("没有属性", 'assert make_tag("br") == "<br>"'),
            a(
                "两个属性按 key 排序",
                'assert make_tag("box", size=3, color="red") == \'<box color="red" size="3">\'',
            ),
            a(
                "数字与中文值",
                'assert make_tag("img", width=100, alt="猫") == \'<img alt="猫" width="100">\'',
            ),
            a("布尔值转换成字符串", 'assert make_tag("input", disabled=True) == \'<input disabled="True">\''),
            a("单个属性", 'assert make_tag("div", id="main") == \'<div id="main">\''),
        ],
    ),
    L(
        8,
        6,
        "递归：阶乘的自我调用",
        "用递归定义 factorial(n)，并处理 n = 0 的边界",
        2,
        ["递归", "基准情形", "return"],
        lesson=r"""## 函数可以调用它自己

递归就是在函数内部再调用自己。写递归要抓住两件事：

1. **基准情形**：什么时候直接返回，不再继续调用；
2. **递归步骤**：把问题变成规模更小、但形式相同的子问题。

```python
def countdown(n):
    if n <= 0:
        return
    print(n)
    countdown(n - 1)

countdown(3)
# 3
# 2
# 1
```

- 每次递归调用都要离基准情形更近，否则会无限递归并报 `RecursionError`。
- 递归函数通常用 `return` 把子问题的结果组合起来。
- 函数调用会占用调用栈，递归层数不能太深。
""",
        task=r"""请用**递归**定义函数 `factorial(n)`：

- 参数 `n` 是非负整数。
- 返回 `n` 的阶乘：`n! = n × (n - 1) × ... × 1`，并规定 `0! = 1`。
- 函数内部必须调用 `factorial` 自身；不要用循环。

例如 `factorial(4)` 应返回 `24`。只需要定义函数。""",
        solution=r"""def factorial(n):
    if n == 0:
        return 1
    return n * factorial(n - 1)
""",
        hints=[
            "先确定最小的情形：n 为 0 时直接返回 1；其他情况要借助 n-1 的阶乘。",
            "递归关系是 n! = n × (n-1)!，所以在函数里写 `return n * factorial(n - 1)`，并让基准情形提前返回。",
            "检查：递归调用有没有缩小参数；基准情形是不是返回 1；不要忘记用 return 返回最终结果。题目不测试负数。",
        ],
        tests=[
            a("0 的阶乘", "assert factorial(0) == 1"),
            a("1 的阶乘", "assert factorial(1) == 1"),
            a("5 的阶乘", "assert factorial(5) == 120"),
            a("10 的阶乘", "assert factorial(10) == 3628800"),
        ],
    ),
    L(
        8,
        7,
        "排序擂台：按分数排名",
        "用 lambda 作为 sorted 的 key，按分数从高到低排名",
        2,
        ["lambda", "sorted", "key 参数", "多级排序"],
        lesson=r"""## 用 key 告诉 sorted 怎么比较

`sorted(列表, key=函数)` 会先用 `key` 函数处理每个元素，再按处理后的结果排序。不想专门写函数时，可以用一次性的 `lambda`：

```python
words = ["peach", "fig", "apricot", "kiwi"]
by_length = sorted(words, key=lambda w: len(w))
print(by_length)      # ['fig', 'kiwi', 'peach', 'apricot']

numbers = [4, 9, 1]
print(sorted(numbers, key=lambda n: -n))   # [9, 4, 1]
```

- `lambda 参数: 表达式` 是一个匿名函数，只能写一个表达式。
- `key` 函数返回的值决定元素的大小关系；返回负数可以实现从大到小。
- `key` 返回元组时，元组会按位置依次比较，可以做多级排序。
- `sorted` 返回新列表，不改动原列表；`列表.sort()` 才会原地排序。
""",
        task=r"""请定义函数 `rank_students(students)`：

- `students` 是列表，每个元素是形如 `{"name": "Mia", "score": 90}` 的字典。
- 返回一个**姓名列表**，按分数从高到低排序。
- 如果分数相同，按姓名的字母顺序升序排列。
- 不要修改传入的列表。

例如传入 Cal（80 分）、Ben（95 分）、Ada（95 分），应返回 `["Ada", "Ben", "Cal"]`。只需要定义函数。""",
        solution=r"""def rank_students(students):
    ordered = sorted(students, key=lambda student: (-student["score"], student["name"]))
    return [student["name"] for student in ordered]
""",
        hints=[
            "先用 `sorted(students, key=...)` 排好学生字典的顺序，再把每个字典的 `name` 取出来组成列表。",
            "分数要从高到低，所以 key 里用负的分数；同分要按姓名升序，所以让 key 返回元组 `(-分数, 姓名)`。",
            "检查：key 接收的是整个学生字典，要用方括号取 `score`、`name`；不要只按姓名排序；确认返回的是姓名列表，不是字典列表。",
        ],
        tests=[
            a(
                "分数与姓名综合排序",
                """
                students = [
                    {"name": "Mia", "score": 90},
                    {"name": "Ada", "score": 95},
                    {"name": "Ben", "score": 95},
                    {"name": "Cal", "score": 80},
                ]
                assert rank_students(students) == ["Ada", "Ben", "Mia", "Cal"]
                assert [s["name"] for s in students] == ["Mia", "Ada", "Ben", "Cal"]
                """,
            ),
            a(
                "没有并列",
                """
                students = [
                    {"name": "Zoe", "score": 70},
                    {"name": "Max", "score": 99},
                    {"name": "Amy", "score": 85},
                ]
                assert rank_students(students) == ["Max", "Amy", "Zoe"]
                """,
            ),
            a("空列表", "assert rank_students([]) == []"),
            a(
                "多人同分",
                """
                students = [
                    {"name": "Kai", "score": 88},
                    {"name": "Zed", "score": 88},
                    {"name": "Amy", "score": 88},
                ]
                assert rank_students(students) == ["Amy", "Kai", "Zed"]
                """,
            ),
        ],
    ),
    L(
        8,
        8,
        "函数当参数：变换流水线",
        "实现 apply_all 与 compose，理解函数可以作为参数和返回值",
        3,
        ["高阶函数", "函数作参数", "函数作返回值", "lambda"],
        lesson=r"""## 函数也是“值”

在 Python 中，函数和数字、字符串一样，可以被赋值、作为参数传入，也可以从另一个函数里返回：

```python
def shout(text):
    return text.upper() + "!"

def call_twice(action, value):
    return action(action(value))

print(call_twice(shout, "hi"))   # HI!!
```

- `call_twice` 的参数 `action` 收到的是一个函数；在函数里加上括号就能调用它。
- `sorted(..., key=...)` 也是把函数当参数传入的例子。
- 返回函数时，返回的是函数对象本身，不要再加括号；调用返回的函数时再加括号。
- 把函数传来传去，可以让同一段流程适配不同的处理方式。
""",
        task=r"""请定义两个函数：

1. `apply_all(func, values)`：
   - 返回一个新列表，依次是 `func` 作用于 `values` 每个元素后的结果；
   - 不能修改原来的 `values` 列表；
   - `values` 可能是空列表。

2. `compose(f, g)`：
   - 返回一个新的函数，假设叫 `h`；
   - 调用 `h(x)` 的结果等于 `f(g(x))`，也就是先执行 `g`，再执行 `f`。

只定义函数，不需要输出。例如 `apply_all(len, ["a", "bb"])` 应返回 `[1, 2]`；如果 `inc(x)` 返回 `x + 1`，`compose(inc, inc)(3)` 应返回 `5`。""",
        solution=r"""def apply_all(func, values):
    return [func(value) for value in values]


def compose(f, g):
    def h(x):
        return f(g(x))

    return h
""",
        hints=[
            "`apply_all` 可以对每个元素调用传入的函数；`compose` 需要在内层再定义一个函数并把它返回。",
            "内层函数可以写成 `def h(x): return f(g(x))`；`compose` 最后返回 `h`（不加括号）。`apply_all` 可以用 `[func(v) for v in values]`。",
            "检查：`apply_all` 的参数顺序是 func 在前、values 在后；返回的是新列表；`compose(f, g)` 必须先 g 后 f；不要漏掉 return。",
        ],
        tests=[
            a("平方变换", "assert apply_all(lambda n: n * 2, [1, 2, 3]) == [2, 4, 6]"),
            a("传入内置函数", 'assert apply_all(len, ["a", "bb", "ccc"]) == [1, 2, 3]'),
            a("空列表", "assert apply_all(str, []) == []"),
            a(
                "不修改原列表",
                """
                numbers = [1, 2, 3]
                assert apply_all(lambda n: n + 1, numbers) == [2, 3, 4]
                assert numbers == [1, 2, 3]
                """,
            ),
            a(
                "组合两个函数",
                """
                inc = lambda x: x + 1
                dbl = lambda x: x * 2
                assert compose(inc, dbl)(5) == 11
                assert compose(dbl, inc)(5) == 12
                """,
            ),
        ],
    ),
    L(
        8,
        9,
        "闭包：专属计数器",
        "用闭包和 nonlocal 实现 make_counter，多个计数器互不影响",
        3,
        ["闭包", "作用域", "nonlocal", "嵌套函数"],
        lesson=r"""## 内层函数记住外层变量

在函数里再定义函数时，内层函数可以访问外层函数的局部变量；即使外层函数已经返回，这些变量依然会被内层函数“记住”，这就是闭包：

```python
def make_adder(step):
    def add(x):
        return x + step
    return add

add_three = make_adder(3)
print(add_three(10))     # 13
print(make_adder(5)(2))  # 7
```

- 内层函数引用了外层函数的变量，返回后仍可使用。
- 如果要在内层函数里**修改**外层变量，需要先写 `nonlocal 变量名`，否则会把变量当成内层局部变量，导致 `UnboundLocalError`。
- 每次调用外层函数，都会创建一个新的、独立的局部变量环境。
""",
        task=r"""请定义函数 `make_counter(start=0)`：

- 它返回一个函数（计数器）。
- 每次调用这个返回的函数，计数就先加 1，再返回加完后的值。
- 初始计数值是 `start`，所以第一次调用返回 `start + 1`。
- 每次调用 `make_counter` 都会得到互不影响的计数器。

例如：

```text
c = make_counter()       # 从 0 开始
c() -> 1
c() -> 2
d = make_counter(10)
d() -> 11
```

只需要定义函数，不需要输出。""",
        solution=r"""def make_counter(start=0):
    count = start

    def counter():
        nonlocal count
        count += 1
        return count

    return counter
""",
        hints=[
            "在 `make_counter` 里定义一个局部变量保存当前计数，再定义一个内层函数；每次内层函数被调用时先加 1 再返回，最后返回内层函数。",
            "内层函数要修改外层变量，必须在它开头写 `nonlocal 计数变量名`；返回时写函数名，不要加括号。",
            "检查：初始值来自参数 `start`；返回的是函数，不是数字；多个计数器各自的变量独立；第一次调用返回 `start + 1`。",
        ],
        tests=[
            a(
                "默认从 0 开始",
                """
                counter = make_counter()
                assert counter() == 1
                assert counter() == 2
                assert counter() == 3
                """,
            ),
            a(
                "自定义起始值",
                """
                other = make_counter(10)
                assert other() == 11
                assert other() == 12
                """,
            ),
            a(
                "两个计数器互不影响",
                """
                first = make_counter()
                second = make_counter()
                assert first() == 1
                assert second() == 1
                assert first() == 2
                assert second() == 2
                """,
            ),
            a(
                "负起始值",
                """
                counter = make_counter(-2)
                assert counter() == -1
                assert counter() == 0
                """,
            ),
        ],
    ),
    L(
        8,
        10,
        "成绩分析函数",
        "综合函数、循环、条件与字典，返回成绩统计结果",
        3,
        ["综合", "函数", "字典", "round()", "列表遍历"],
        lesson=r"""## 把多个步骤收进一个函数

综合函数通常先处理边界情况，再遍历数据，最后把结果放进字典返回：

```python
def parcel_report(weights):
    if not weights:
        return {"count": 0, "total": 0.0}
    total = sum(weights)
    return {"count": len(weights), "total": round(total, 2)}

print(parcel_report([1.2, 2.3]))   # {'count': 2, 'total': 3.5}
```

- 函数的输入、输出结构要在设计时写清楚，字典的键名一旦确定就不要改。
- 先写空输入等边界情况的返回值，能让后面的代码更简单。
- `round(x, 1)` 可以保留一位小数；字典的键值对用 `{键: 值}` 创建。
- `return` 之后函数就结束，把最终结果放在函数末尾的 `return` 中。
""",
        task=r"""请定义函数 `analyze_scores(scores)`，其中 `scores` 是数字列表（可能为空）：

- 返回一个字典，恰好包含下面五个键：
  - `"count"`：成绩个数；
  - `"max"`：最高分，空列表时为 `None`；
  - `"min"`：最低分，空列表时为 `None`；
  - `"average"`：平均分，保留 1 位小数（用 `round(..., 1)`），空列表时为 `0.0`；
  - `"pass_count"`：大于等于 60 的成绩个数，空列表时为 `0`。
- 非空列表中 `average` 要返回浮点数，例如 `80.0`。
- 不要修改传入的列表。

例如 `analyze_scores([50, 60, 70])` 返回：

```python
{"count": 3, "max": 70, "min": 50, "average": 60.0, "pass_count": 2}
```

（字典键的顺序不会影响判题。）""",
        solution=r"""def analyze_scores(scores):
    if not scores:
        return {
            "count": 0,
            "max": None,
            "min": None,
            "average": 0.0,
            "pass_count": 0,
        }
    return {
        "count": len(scores),
        "max": max(scores),
        "min": min(scores),
        "average": round(sum(scores) / len(scores), 1),
        "pass_count": sum(1 for score in scores if score >= 60),
    }
""",
        hints=[
            "先处理空列表，直接返回全空统计；非空时计数、最值、及格数可以遍历或使用内置函数，平均分用总和除以个数。",
            "可以用 `sum()`、`max()`、`min()`、`len()`；及格个数可以写 `sum(1 for s in scores if s >= 60)`；平均分用 `round(sum(scores) / len(scores), 1)`；最后把五个结果放进字典一次 return。",
            "检查键名和类型：空列表的 max/min 是 None、average 是 0.0；非空 average 是浮点数；不要漏掉 pass_count；不要修改 scores。",
        ],
        tests=[
            a(
                "一组成绩",
                'assert analyze_scores([90, 80, 70]) == {"count": 3, "max": 90, "min": 70, "average": 80.0, "pass_count": 3}',
            ),
            a(
                "60 分边界",
                'assert analyze_scores([59, 60, 61, 100]) == {"count": 4, "max": 100, "min": 59, "average": 70.0, "pass_count": 3}',
            ),
            a(
                "平均分保留一位小数",
                'assert analyze_scores([90, 80, 77]) == {"count": 3, "max": 90, "min": 77, "average": 82.3, "pass_count": 3}',
            ),
            a(
                "空列表",
                'assert analyze_scores([]) == {"count": 0, "max": None, "min": None, "average": 0.0, "pass_count": 0}',
            ),
            a(
                "单元素且不修改原列表",
                """
                scores = [100]
                assert analyze_scores(scores) == {"count": 1, "max": 100, "min": 100, "average": 100.0, "pass_count": 1}
                assert scores == [100]
                """,
            ),
        ],
    ),
]
