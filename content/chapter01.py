"""Chapter 1 — 起点村 · 基础语法 (10 levels).

Authored as Python strings so Markdown and code blocks are easy to edit;
tools/build_content.py turns this into data/levels.json.
"""

LEVELS = [
    {
        "id": 1,
        "chapterId": 1,
        "orderInChapter": 1,
        "title": "第一行代码",
        "summary": "从空白编辑器写出两行输出，并处理字符串里的双引号",
        "difficulty": 1,
        "concepts": ["print()", "字符串", "引号"],
        "lesson": r"""## 让程序开口说话

在 Python 里，让程序输出文字只需要一个 `print()`：

```python
print("你好，世界")
```

- `print(...)` 会把括号里的内容显示在屏幕上；一个 `print()` 输出一行。
- 文字（字符串）要用一对**英文引号**包起来，单引号 `'...'` 和双引号 `"..."` 都可以。
- 想输出多行，就多写几个 `print()`。
- 括号、引号都要用英文符号；中文的 `（）`、`“”` 会让 Python 报错。
""",
        "task": """请从**空白编辑器**开始，编写程序输出下面两行：

```text
PyQuest
"Hello, Python!"
```

第二行**本身**要带一对英文双引号；两行之外不要输出其他内容。""",
        "starterCode": "",
        "solution": "print(\"PyQuest\")\nprint('\"Hello, Python!\"')\n",
        "hints": [
            "需要输出两行，就写两次 `print()`。第二行的文字里本身带双引号，外层引号要想办法避开冲突。",
            "两种写法都可以：把整个字符串用单引号包住；或者继续用双引号，把文字里的双引号写成 `\\\"`。",
            "逐行检查：第一行是 `PyQuest`；第二行开头和结尾各有一个英文双引号；`Python` 的大小写、逗号和感叹号不要错。",
        ],
        "needsInput": False,
        "tests": [
            {"name": "两行问候", "input": "", "expected": 'PyQuest\n"Hello, Python!"'},
        ],
    },
    {
        "id": 2,
        "chapterId": 1,
        "orderInChapter": 2,
        "title": "让程序说三行话",
        "summary": "用多个 print() 分行输出，顺便认识注释",
        "difficulty": 1,
        "concepts": ["print()", "注释"],
        "lesson": r"""## 一行一行地执行

`print()` 可以写很多次，Python 会从上到下依次执行：

```python
print("早上好")
print("下午好")
print()          # 输出一个空行
```

以 `#` 开头的是**注释**，Python 会忽略它，只留给人看：

```python
# 这是一条注释
print("你好")   # 行尾也可以写注释
```
""",
        "task": """请输出下面三行文字：

```text
PyQuest
Python 第一课
准备出发！
```

可以用三个 `print()` 完成；`#` 注释可写可不写，不会被判错。""",
        "starterCode": "",
        "solution": 'print("PyQuest")\nprint("Python 第一课")\nprint("准备出发！")\n',
        "hints": [
            "程序从上往下执行；要输出三行，就写三个 `print()`。",
            '三行分别写 `print("PyQuest")`、`print("Python 第一课")` 和 `print("准备出发！")`。',
            "检查第二行的“第一课”和第三行的中文感叹号，三行顺序不能调换。`#` 开头的注释不会影响输出。",
        ],
        "needsInput": False,
        "tests": [
            {
                "name": "三行开场白",
                "input": "",
                "expected": "PyQuest\nPython 第一课\n准备出发！",
            },
        ],
    },
    {
        "id": 3,
        "chapterId": 1,
        "orderInChapter": 3,
        "title": "变量：给数据贴标签",
        "summary": "创建 name、age、city 三个变量并输出",
        "difficulty": 1,
        "concepts": ["变量", "赋值"],
        "lesson": r"""## 把数据装进“贴了名字的盒子”

变量用 `=` 赋值：名字写在左边，值写在右边。

```python
fruit = "苹果"
count = 3
print(fruit, count)   # 输出：苹果 3
```

- 这里的 `=` 是**赋值**，不是数学里的“相等”。
- 变量名由字母、数字、下划线组成，不能以数字开头，区分大小写。
- 字符串要加引号，数字不加引号；不同类型的值可以放进不同的变量。
""",
        "task": """请创建三个变量并赋值：

- `name` 为字符串 `"小满"`
- `age` 为整数 `16`
- `city` 为字符串 `"杭州"`

然后每个变量单独占一行输出，顺序依次为 `name`、`age`、`city`。""",
        "starterCode": "",
        "solution": 'name = "小满"\nage = 16\ncity = "杭州"\nprint(name)\nprint(age)\nprint(city)\n',
        "hints": [
            '变量用 `=` 赋值：名字写在左边，值写在右边，例如 `name = "小满"`。',
            "依次写 `name = \"小满\"`、`age = 16`、`city = \"杭州\"`。字符串有引号，数字不加引号。",
            "用 `print(name)`、`print(age)`、`print(city)` 各输出一行；不要用引号把变量名包起来，否则输出的就是字面文字。",
        ],
        "needsInput": False,
        "tests": [
            {
                "name": "变量值与类型正确",
                "input": "",
                "assertion": (
                    'assert name == "小满" and isinstance(name, str)\n'
                    "assert age == 16 and type(age) is int\n"
                    'assert city == "杭州" and isinstance(city, str)'
                ),
            },
            {"name": "三行输出", "input": "", "expected": "小满\n16\n杭州"},
        ],
    },
    {
        "id": 4,
        "chapterId": 1,
        "orderInChapter": 4,
        "title": "四种基本类型",
        "summary": "认识 str、int、float、bool，并用 type() 查看类型",
        "difficulty": 1,
        "concepts": ["数据类型", "type()"],
        "lesson": r"""## Python 的四种常用类型

| 类型 | 名称 | 例子 |
| --- | --- | --- |
| `str` | 字符串 | `"apple"` |
| `int` | 整数 | `42` |
| `float` | 浮点数 | `1.5` |
| `bool` | 布尔值 | `True` / `False` |

用 `type()` 可以查看一个值的类型：

```python
print(type("hello"))   # <class 'str'>
print(type(42))        # <class 'int'>
```

`True` 和 `False` 的首字母要大写；字符串才需要引号，数字不需要。`type()` 的返回值可以直接用 `print()` 输出。
""",
        "task": """请创建四个变量：

- `s = "PyQuest"`
- `n = 100`
- `f = 2.5`
- `b = False`

然后按 `s`、`n`、`f`、`b` 的顺序，各用一行输出它们的类型（使用 `type()`）。""",
        "starterCode": "",
        "solution": (
            's = "PyQuest"\nn = 100\nf = 2.5\nb = False\n'
            "print(type(s))\nprint(type(n))\nprint(type(f))\nprint(type(b))\n"
        ),
        "hints": [
            "用 `type(变量)` 得到类型，然后用 `print()` 输出。",
            "依次写出 `s = \"PyQuest\"`、`n = 100`、`f = 2.5`、`b = False`，再写四行 `print(type(...))`。",
            "`False` 的 F 要大写；`2.5` 不要加引号。检查四行顺序是 s、n、f、b。",
        ],
        "needsInput": False,
        "tests": [
            {
                "name": "四个变量的值和类型",
                "input": "",
                "assertion": (
                    'assert s == "PyQuest" and type(s) is str\n'
                    "assert n == 100 and type(n) is int\n"
                    "assert f == 2.5 and type(f) is float\n"
                    "assert b is False and type(b) is bool"
                ),
            },
            {
                "name": "四行类型输出",
                "input": "",
                "expected": "<class 'str'>\n<class 'int'>\n<class 'float'>\n<class 'bool'>",
            },
        ],
    },
    {
        "id": 5,
        "chapterId": 1,
        "orderInChapter": 5,
        "title": "和程序对话",
        "summary": "用 input() 读入名字，再用 + 拼接欢迎语",
        "difficulty": 1,
        "concepts": ["input()", "字符串拼接"],
        "lesson": r"""## 让程序读取输入

`input()` 会暂停程序，等待用户输入一行文字，然后把这一行作为**字符串**返回：

```python
fruit = input()
print("我喜欢吃" + fruit)
```

- `input()` 读到的永远是字符串，即使你输入的是数字。
- 用 `+` 可以拼接字符串。
- 为了自动判题，请**直接写 `input()`，不要加提示语**；提示语也会被打印到输出里，导致结果多出内容。
""",
        "task": """请读入一个人的名字，然后输出：

```text
<名字>，欢迎来到 PyQuest！
```

例如输入 `小满`，应输出 `小满，欢迎来到 PyQuest！`。注意：使用 `input()` 时不要加提示语。""",
        "starterCode": "",
        "solution": 'name = input()\nprint(name + "，欢迎来到 PyQuest！")\n',
        "hints": [
            "先用 `input()` 把名字读进变量，再用 `+` 拼接字符串并输出。",
            '可以写 `print(name + "，欢迎来到 PyQuest！")`，注意逗号和感叹号都在引号里面。',
            '检查 `input()` 的括号里是空的；如果写成 `input("请输入：")`，提示语会被一起打印，判题就会失败。',
        ],
        "needsInput": True,
        "tests": [
            {"name": "中文名字", "input": "小满\n", "expected": "小满，欢迎来到 PyQuest！"},
            {"name": "英文名字", "input": "Ada\n", "expected": "Ada，欢迎来到 PyQuest！"},
            {"name": "带空格的名字", "input": "Python 学员\n", "expected": "Python 学员，欢迎来到 PyQuest！"},
        ],
    },
    {
        "id": 6,
        "chapterId": 1,
        "orderInChapter": 6,
        "title": "类型转换",
        "summary": "把 input() 读到的文本转换成整数和浮点数",
        "difficulty": 1,
        "concepts": ["int()", "float()", "类型转换"],
        "lesson": r"""## 字符串不是数字

`input()` 读到的内容默认是 `str`。要参与数学计算，往往要先转换类型：

```python
count = int("42")       # 整数 42
price = float("9.75")   # 浮点数 9.75
label = str(2024)       # 字符串 "2024"
```

- `int("42")` 把字符串变成整数；`float("9.75")` 把字符串变成浮点数。
- 如果内容不是合法的数字格式，例如 `int("abc")`，会报 `ValueError`。
- `input()` 里同样不要加提示语。
""",
        "task": """请读入一个整数的文本（例如 `25`），然后：

1. 把它转换成整数并输出；
2. 把它转换成浮点数并输出。

两行输出，例如输入 `25`：

```text
25
25.0
```

不要给 `input()` 加提示语。""",
        "starterCode": "",
        "solution": "text = input()\nprint(int(text))\nprint(float(text))\n",
        "hints": [
            "`int(text)` 得到整数，`float(text)` 得到浮点数。",
            "读完 `text = input()` 后，写 `print(int(text))` 和 `print(float(text))` 两行。",
            "先输出整数，再输出浮点数；浮点数的结果会显示 `.0`，例如 `25.0`。",
        ],
        "needsInput": True,
        "tests": [
            {"name": "25 的转换", "input": "25\n", "expected": "25\n25.0"},
            {"name": "7 的转换", "input": "7\n", "expected": "7\n7.0"},
            {"name": "100 的转换", "input": "100\n", "expected": "100\n100.0"},
        ],
    },
    {
        "id": 7,
        "chapterId": 1,
        "orderInChapter": 7,
        "title": "算术运算",
        "summary": "读入 a 和 b，依次输出七种运算的结果",
        "difficulty": 2,
        "concepts": ["算术运算符", "输入"],
        "lesson": r"""## 七种算术运算符

| 运算符 | 含义 | 例子 |
| --- | --- | --- |
| `+` | 加 | `7 + 2` → `9` |
| `-` | 减 | `7 - 2` → `5` |
| `*` | 乘 | `7 * 2` → `14` |
| `/` | 普通除法，结果是浮点数 | `7 / 2` → `3.5` |
| `//` | 整除，向下取整 | `7 // 2` → `3` |
| `%` | 取余数 | `7 % 2` → `1` |
| `**` | 乘方 | `7 ** 2` → `49` |

从输入读到的数字是字符串，做算术前记得先用 `int()` 转换。`input()` 里不要加提示语；每个 `print()` 默认占一行。
""",
        "task": """请读入两个整数 `a` 和 `b`（各占一行），然后依次输出：

1. `a + b`
2. `a - b`
3. `a * b`
4. `a / b`
5. `a // b`
6. `a % b`
7. `a ** b`

每个结果单独占一行。例如输入 `17` 和 `5`，应输出：

```text
22
12
85
3.4
3
2
1419857
```

注意普通除法会用浮点数表示，例如 `8 / 2` 输出 `4.0`。不要给 `input()` 加提示语。""",
        "starterCode": "",
        "solution": (
            "a = int(input())\nb = int(input())\n"
            "print(a + b)\nprint(a - b)\nprint(a * b)\n"
            "print(a / b)\nprint(a // b)\nprint(a % b)\nprint(a ** b)\n"
        ),
        "hints": [
            "先读入 `a`、`b` 并转成整数，然后按题目顺序写七个 `print()`。",
            "七个表达式依次是 `a + b`、`a - b`、`a * b`、`a / b`、`a // b`、`a % b`、`a ** b`。",
            "注意第 4 个是 `/`（结果是浮点数），第 5 个是 `//`；`a ** b` 表示 a 的 b 次方。不要漏掉任何一行。",
        ],
        "needsInput": True,
        "tests": [
            {
                "name": "17 和 5",
                "input": "17\n5\n",
                "expected": "22\n12\n85\n3.4\n3\n2\n1419857",
            },
            {
                "name": "20 和 4",
                "input": "20\n4\n",
                "expected": "24\n16\n80\n5.0\n5\n0\n160000",
            },
            {"name": "9 和 2", "input": "9\n2\n", "expected": "11\n7\n18\n4.5\n4\n1\n81"},
        ],
    },
    {
        "id": 8,
        "chapterId": 1,
        "orderInChapter": 8,
        "title": "漂亮的输出",
        "summary": "用 f-string 把变量嵌进句子",
        "difficulty": 2,
        "concepts": ["f-string", "格式化"],
        "lesson": r"""## 在字符串里“挖空”

在字符串前面加一个 `f`，就可以在 `{}` 里直接放变量或表达式，这叫 **f-string**：

```python
fruit = "苹果"
price = 3.5
print(f"一个{fruit} {price} 元")
print(f"买两个需要 {price * 2} 元")
```

- `{}` 里可以放变量名，也可以放表达式。
- 花括号外面的文字会原样输出。
- 字符串前别忘了 `f`；花括号要用英文 `{}`。
""",
        "task": """请读入名字和最喜欢的编程语言（各占一行），然后输出：

```text
你好，<名字>！你最喜欢的语言是 <语言>。
```

例如输入：

```text
小满
Python
```

输出：

```text
你好，小满！你最喜欢的语言是 Python。
```

请使用 f-string，不要给 `input()` 加提示语。""",
        "starterCode": "",
        "solution": 'name = input()\nlanguage = input()\nprint(f"你好，{name}！你最喜欢的语言是 {language}。")\n',
        "hints": [
            'f-string 的写法是 `f"...{变量}..."`，开头一定要有 `f`。',
            '读入 `name` 和 `language` 后，写 `print(f"你好，{name}！你最喜欢的语言是 {language}。")`。',
            "检查花括号是英文 `{}`，句子里的中文标点（`！` 和 `。`）与题目一致；不要把 `{name}` 写成 `name`。",
        ],
        "needsInput": True,
        "tests": [
            {
                "name": "小满学 Python",
                "input": "小满\nPython\n",
                "expected": "你好，小满！你最喜欢的语言是 Python。",
            },
            {
                "name": "Ada 学 JavaScript",
                "input": "Ada\nJavaScript\n",
                "expected": "你好，Ada！你最喜欢的语言是 JavaScript。",
            },
            {
                "name": "带空格的名字",
                "input": "Python 学员\nGo\n",
                "expected": "你好，Python 学员！你最喜欢的语言是 Go。",
            },
        ],
    },
    {
        "id": 9,
        "chapterId": 1,
        "orderInChapter": 9,
        "title": "综合：个人名片",
        "summary": "用 input、int 和 f-string 输出四行个人名片",
        "difficulty": 2,
        "concepts": ["input()", "int()", "f-string", "综合"],
        "lesson": r"""## 把学过的内容串起来

综合题可以先把要做的事拆成几步：

1. 用 `input()` 读入文本；
2. 需要计算数字时，用 `int()` 把输入转成整数；
3. 用 f-string 把变量和计算结果放进句子里。

```python
fruit = "苹果"
count = int(input())
print(f"{count} 个{fruit}，一共 {count * 3} 元")
```

用 `input()` 读数据时不要加提示语。
""",
        "task": """请依次读入：姓名、年龄、城市（各占一行）。年龄是整数。按下面格式输出四行：

```text
姓名：<姓名>
年龄：<年龄>
城市：<城市>
明年年龄：<年龄 + 1>
```

例如输入：

```text
小满
16
杭州
```

输出：

```text
姓名：小满
年龄：16
城市：杭州
明年年龄：17
```

不要给 `input()` 加提示语。""",
        "starterCode": "",
        "solution": (
            "name = input()\nage = int(input())\ncity = input()\n"
            'print(f"姓名：{name}")\n'
            'print(f"年龄：{age}")\n'
            'print(f"城市：{city}")\n'
            'print(f"明年年龄：{age + 1}")\n'
        ),
        "hints": [
            "前三行直接输出读入的三个变量，第四行要用 `age + 1` 算出来。",
            '四个 `print()` 可以写成：`print(f"姓名：{name}")`、`print(f"年龄：{age}")`、`print(f"城市：{city}")`、`print(f"明年年龄：{age + 1}")`。',
            "`age` 要用 `int(input())` 读成整数，否则 `age + 1` 会报错；注意每行标签和中文冒号，先姓名、再年龄、再城市、最后明年年龄。",
        ],
        "needsInput": True,
        "tests": [
            {
                "name": "小满的名片",
                "input": "小满\n16\n杭州\n",
                "expected": "姓名：小满\n年龄：16\n城市：杭州\n明年年龄：17",
            },
            {
                "name": "阿星的名片",
                "input": "阿星\n20\n成都\n",
                "expected": "姓名：阿星\n年龄：20\n城市：成都\n明年年龄：21",
            },
            {
                "name": "英文城市",
                "input": "Ada\n9\nLondon\n",
                "expected": "姓名：Ada\n年龄：9\n城市：London\n明年年龄：10",
            },
        ],
    },
    {
        "id": 10,
        "chapterId": 1,
        "orderInChapter": 10,
        "title": "挑战：长方形计算器",
        "summary": "读入长和宽，计算并输出长方形的面积与周长",
        "difficulty": 3,
        "concepts": ["input()", "int()", "f-string", "综合挑战"],
        "lesson": r"""## 把问题拆成三步

遇到综合挑战，先别急着写代码，按顺序想清楚：

1. 需要读入哪些数字？分别用什么类型保存？
2. 中间结果怎么算？先把它们存进变量。
3. 输出格式是什么？用 f-string 一行行拼出来。

```python
number = int(input())
double = number * 2
print(f"{number} 的两倍是 {double}")
```

题目需要的计算公式可以在提示里找到；先试着自己回忆或推导。
""",
        "task": """请依次读入长方形的长和宽（两个整数，各占一行），输出：

```text
面积：<长 × 宽>
周长：<(长 + 宽) × 2>
```

例如输入：

```text
5
3
```

输出：

```text
面积：15
周长：16
```

不要给 `input()` 加提示语。""",
        "starterCode": "",
        "solution": (
            "length = int(input())\nwidth = int(input())\n"
            "area = length * width\nperimeter = (length + width) * 2\n"
            'print(f"面积：{area}")\nprint(f"周长：{perimeter}")\n'
        ),
        "hints": [
            "面积用 `length * width` 计算，周长用 `(length + width) * 2` 计算。",
            '先把两个结果分别存进变量，再用 f-string 输出：`print(f"面积：{area}")`、`print(f"周长：{perimeter}")`。',
            "两个输入都要用 `int(input())`；输出顺序是面积在前、周长在后，标签里的冒号是中文冒号。",
        ],
        "needsInput": True,
        "tests": [
            {"name": "5 × 3", "input": "5\n3\n", "expected": "面积：15\n周长：16"},
            {"name": "10 × 10", "input": "10\n10\n", "expected": "面积：100\n周长：40"},
            {"name": "7 × 2", "input": "7\n2\n", "expected": "面积：14\n周长：18"},
        ],
    },
]
