"""Chapter 10 — 星辰之巅 · 进阶与综合 (10 levels).

Levels 91-100.  Only the standard library is used (math, json plus builtins).
File exercises use relative filenames, write then read back, and never rely on
files left behind by a previous test.
"""
from content._common import L, a, t

LEVELS = [
    L(
        10,
        1,
        "安全除法：异常处理",
        "用 try/except 处理转换失败和除以 0 的情况",
        2,
        ["try", "except", "ValueError", "ZeroDivisionError"],
        lesson=r"""## 出错时不要让程序直接崩溃

当代码可能出错时，可以把可能出错的语句放进 `try`，在 `except` 里处理异常：

```python
try:
    count = int("十二")
except ValueError:
    count = 0
print(count)      # 0

try:
    ratio = 9 / 0
except ZeroDivisionError:
    print("这次运算被跳过了")
```

- 转换失败通常抛出 `ValueError`，除以 0 抛出 `ZeroDivisionError`。
- 一个 `try` 可以有多个 `except` 分支，按从上到下的顺序匹配。
- 捕获异常后可以设置备用值、输出错误信息或提前结束；不要让程序带着错误继续运行。
- `except Exception` 能捕获很多异常，但初学阶段建议写具体的异常类型。
""",
        task=r"""请依次读入两行文本，每行应该是一个整数。尝试把它们转成整数并计算第一个数除以第二个数的结果：

- 如果能计算，输出结果，保留两位小数；
- 如果某一行无法转换为整数，输出：`错误：请输入整数`
- 如果第二个数是 0，输出：`错误：除数不能为 0`

不要给 `input()` 加提示语。例如输入：

```text
10
4
```
输出 `2.50`；输入 `7` 和 `0`，输出 `错误：除数不能为 0`。""",
        solution=r"""try:
    a = int(input())
    b = int(input())
    print(f"{a / b:.2f}")
except ValueError:
    print("错误：请输入整数")
except ZeroDivisionError:
    print("错误：除数不能为 0")
""",
        hints=[
            "先读两行，把转换和除法放进同一个 try 块；类型转换失败会触发 ValueError，除数为 0 会触发 ZeroDivisionError。",
            "可以分别写两个 except：`except ValueError:` 处理输入错误，`except ZeroDivisionError:` 处理除零；只有转换成功后才能做除法。",
            "检查错误提示的冒号和文字是否与题目一致；正确结果保留两位小数；不要在 input() 里写提示语。",
        ],
        tests=[
            t("整除结果", "2.50", input="10\n4\n"),
            t("除数为零", "错误：除数不能为 0", input="7\n0\n"),
            t("第一个数不是整数", "错误：请输入整数", input="abc\n2\n"),
            t("第二个数不是整数", "错误：请输入整数", input="8\n2.5\n"),
            t("结果为零", "0.00", input="0\n5\n"),
        ],
        needs_input=True,
    ),
    L(
        10,
        2,
        "数学工具箱：math 模块",
        "用 math.pi 和 math.sqrt 计算圆与直角三角形的结果",
        2,
        ["import math", "math.pi", "math.sqrt", "round()"],
        lesson=r"""## 标准库：拿来就能用的工具箱

标准库随 Python 一起安装，不需要额外安装。使用前先 `import`：

```python
import math

print(math.floor(4.8))     # 4
print(math.ceil(4.2))      # 5
print(math.sqrt(81))       # 9.0
print(math.gcd(28, 42))    # 14
print(round(math.pi, 3))   # 3.142
```

- `import math` 之后用 `math.函数名` 或 `math.常量名`。
- `math.pi` 是圆周率；`math.sqrt(x)` 返回平方根；`math.floor` 向下取整，`math.ceil` 向上取整。
- 也可以写 `from math import sqrt, pi`，之后直接用 `sqrt`、`pi`，但注意不要和自定义名字冲突。
- 需要幂运算时，`x ** 0.5` 和 `math.sqrt(x)` 都可以。
""",
        task=r"""请定义两个函数：

1. `circle_stats(radius)`：
   - 接收圆的半径 `radius`（非负数）；
   - 返回元组 `(面积, 周长)`，面积是 `π × radius²`，周长是 `2 × π × radius`；
   - 两个结果都用 `round(..., 2)` 保留两位小数，并使用 `math.pi`。

2. `hypotenuse(a, b)`：
   - 接收直角三角形的两条直角边长度 `a`、`b`；
   - 返回斜边长度（浮点数）：`math.sqrt(a ** 2 + b ** 2)`。

只定义函数，不需要输出。例如 `circle_stats(1)` 应返回 `(3.14, 6.28)`；`hypotenuse(3, 4)` 应返回 `5.0`。""",
        solution=r"""import math


def circle_stats(radius):
    area = math.pi * radius ** 2
    circumference = 2 * math.pi * radius
    return round(area, 2), round(circumference, 2)


def hypotenuse(a, b):
    return math.sqrt(a ** 2 + b ** 2)
""",
        hints=[
            "先 `import math`；面积用 π 乘半径的平方，周长用 2 乘 π 乘半径，再用 round 保留两位；斜边用 math.sqrt。",
            "函数里写 `math.pi * radius ** 2` 和 `2 * math.pi * radius`；`return` 时把两个结果写成元组；斜边写 `math.sqrt(a ** 2 + b ** 2)`。",
            "检查计算顺序（半径平方、周长不要多乘半径）；圆函数的结果是元组且已 round；斜边函数不要 round；函数名和参数顺序与题目一致。",
        ],
        tests=[
            a("半径为 1", "assert circle_stats(1) == (3.14, 6.28)"),
            a("半径为 2.5", "assert circle_stats(2.5) == (19.63, 15.71)"),
            a("半径为 0", "assert circle_stats(0) == (0.0, 0.0)"),
            a("3-4-5 三角形", "assert abs(hypotenuse(3, 4) - 5.0) < 1e-9"),
            a(
                "另一组斜边",
                """
                assert abs(hypotenuse(5, 12) - 13.0) < 1e-9
                assert abs(hypotenuse(1, 1) - 2 ** 0.5) < 1e-9
                """,
            ),
        ],
    ),
    L(
        10,
        3,
        "日记本：文件写入与读取",
        "用 with open 和 UTF-8 写入 diary.txt，再读回内容",
        2,
        ["文件读写", "with open", 'encoding="utf-8"', "相对路径"],
        lesson=r"""## 把数据存进文件

用 `open()` 打开文件，配合 `with` 可以保证离开代码块时自动关闭文件。处理中文文本时记得写上 `encoding="utf-8"`：

```python
with open("notes.txt", "w", encoding="utf-8") as f:
    f.write("示例文字 A\n")
    f.write("示例文字 B\n")

with open("notes.txt", "r", encoding="utf-8") as f:
    text = f.read()

print(text, end="")
```

- `"w"` 是写入模式：文件不存在会新建，存在会清空后重写；`"r"` 是读取模式。
- `f.write(文字)` 不会自动换行，需要自己写 `"\n"`；`f.read()` 一次读出全部内容。
- `with` 块结束时文件会自动关闭，不需要手动调用 `close()`。
- 这里的 `notes.txt` 是**相对路径**，表示当前工作目录下的文件；本题要用的文件名以任务为准。
- 题目中不要依赖运行前文件里已有的内容，自己写入后再读回。
""",
        task=r"""请依次读入三行文字，并完成：

1. 用 `with open("diary.txt", "w", encoding="utf-8")` 把三行文字写入 `diary.txt`，每行末尾写一个换行符 `\n`；
2. 再用 `with open("diary.txt", "r", encoding="utf-8")` 读回整个文件；
3. 把读到的内容**原样**输出，不要添加标题或其他文字。

不要给 `input()` 加提示语。例如输入：

```text
今天学了文件
with open 更安全
明天继续
```
输出就是这三行文字（顺序相同）。""",
        solution=r"""line1 = input()
line2 = input()
line3 = input()

with open("diary.txt", "w", encoding="utf-8") as f:
    f.write(line1 + "\n")
    f.write(line2 + "\n")
    f.write(line3 + "\n")

with open("diary.txt", "r", encoding="utf-8") as f:
    content = f.read()

print(content, end="")
""",
        hints=[
            "先读三行存进变量；用写入模式的 open 打开 diary.txt，把三行写进去并加上换行；再用读取模式打开同一文件名读回。",
            r'写入可以调用三次 `f.write(变量 + "\n")`；读取用 `f.read()` 存进变量，再用 `print(内容, end="")` 输出（末尾多一个换行不影响判题）。',
            '检查两个 open 都带 `encoding="utf-8"`；写模式是 "w"、读模式是 "r"；文件名是完全一致的 diary.txt；读和写是两个 with 块，不要同时用同一个文件对象。',
        ],
        tests=[
            t(
                "中文三行",
                "今天学了文件\nwith open 更安全\n明天继续",
                input="今天学了文件\nwith open 更安全\n明天继续\n",
            ),
            t("英文三行", "Alpha\nBeta\nGamma", input="Alpha\nBeta\nGamma\n"),
            t("中间有一行空行", "第一行\n\n第三行", input="第一行\n\n第三行\n"),
            a(
                "确认 diary.txt 中的内容",
                """
                with open("diary.txt", "r", encoding="utf-8") as check_file:
                    assert check_file.read().splitlines() == ["晨光", "午风", "夜色"]
                """,
                input="晨光\n午风\n夜色\n",
            ),
        ],
        needs_input=True,
    ),
    L(
        10,
        4,
        "数字发生器：生成器",
        "定义 even_numbers(limit) 生成器，用 yield 逐个产生偶数",
        2,
        ["生成器", "yield", "next()", "for 循环"],
        lesson=r"""## 需要时再产生下一个值

在函数里使用 `yield` 后，这个函数就变成了生成器函数。调用它不会立刻执行完，而是返回一个生成器对象，每次请求下一个值时才继续执行：

```python
def powers_of_two(limit):
    value = 1
    while value <= limit:
        yield value
        value *= 2

for number in powers_of_two(10):
    print(number)        # 1 2 4 8（各占一行）

gen = powers_of_two(4)
print(next(gen))         # 1
print(next(gen))         # 2
```

- `yield` 会把一个值交出去，并暂停函数；下一次 `next()` 或循环取下一个值时从暂停处继续。
- 生成器用完后继续调用 `next()` 会抛出 `StopIteration`。
- 生成器适合逐个处理大量数据，不需要一次性把所有结果放进列表。
""",
        task=r"""请定义生成器函数 `even_numbers(limit)`：

- 按从小到大的顺序，用 `yield` 逐个产生从 2 到 `limit`（包含 `limit`）之间的所有偶数。
- 如果 `limit` 小于 2，不产生任何值（不能报错）。
- 不要返回列表，必须使用 `yield`。

只需要定义函数，不需要输出。例如 `list(even_numbers(6))` 得到 `[2, 4, 6]`，`list(even_numbers(7))` 也得到 `[2, 4, 6]`。""",
        solution=r"""def even_numbers(limit):
    for number in range(2, limit + 1, 2):
        yield number
""",
        hints=[
            "用 for 循环遍历 `range(2, limit + 1)`，在循环里判断偶数后 `yield` 出去；limit 小于 2 时循环自然不执行。",
            "判断偶数用 `n % 2 == 0`；注意 `range` 的结束值不包含上限，所以要写 `limit + 1`；不要返回列表。",
            "检查函数体里有 yield；limit=2 应只产生 2；limit=1 和 0 应产生空结果；调用后得到的是生成器，可以传给 list() 或 next()。",
        ],
        tests=[
            a(
                "上限为 6 和 7",
                """
                assert list(even_numbers(6)) == [2, 4, 6]
                assert list(even_numbers(7)) == [2, 4, 6]
                """,
            ),
            a(
                "小上限",
                """
                assert list(even_numbers(2)) == [2]
                assert list(even_numbers(1)) == []
                assert list(even_numbers(0)) == []
                """,
            ),
            a(
                "生成器协议",
                """
                gen = even_numbers(6)
                assert iter(gen) is gen
                assert next(gen) == 2
                assert next(gen) == 4
                assert list(gen) == [6]
                """,
            ),
            a(
                "上限为 20",
                "assert list(even_numbers(20)) == [2, 4, 6, 8, 10, 12, 14, 16, 18, 20]",
            ),
        ],
    ),
    L(
        10,
        5,
        "单词体检：推导式综合",
        "用列表、字典、集合推导式一次生成单词报告",
        3,
        ["列表推导式", "字典推导式", "集合推导式", "综合"],
        lesson=r"""## 三种推导式，一次回顾

推导式把“循环 + 条件 + 收集”写成一个表达式：

```python
numbers = [1, 2, 3, 4, 5]

squares = [n * n for n in numbers]                  # 列表推导式
big_squares = {n: n * n for n in numbers if n > 2}  # 字典推导式
last_digits = {n % 3 for n in numbers}              # 集合推导式

print(squares)       # [1, 4, 9, 16, 25]
print(big_squares)   # {3: 9, 4: 16, 5: 25}
print(last_digits)   # {0, 1, 2}
```

- 列表推导式用 `[]`，结果是有序列表；字典推导式用 `{键: 值 ...}`；集合推导式用 `{值 ...}`。
- `if` 条件写在 `for` 后面，筛选符合条件的元素。
- 字典推导式里重复的键会保留最后加入的值；集合会自动去重，顺序不保证。
- 不要在推导式里写太复杂的逻辑，必要时拆成普通循环更容易读。
""",
        task=r"""请定义函数 `word_report(words)`：

- `words` 是单词列表，单词互不相同，都是非空英文字符串（小写字母）。
- 返回一个字典，恰好包含下面三个键：
  - `"long_words"`：长度大于等于 5 的单词列表，保持原来的顺序；
  - `"lengths"`：字典，键是每个单词，值是该单词的长度；
  - `"initials"`：集合，包含每个单词的首字母（小写）。
- 不要修改传入的列表。

例如 `word_report(["pear", "grape"])` 返回：

```text
{
    "long_words": ["grape"],
    "lengths": {"pear": 4, "grape": 5},
    "initials": {"p", "g"},
}
```

（字典和集合的显示顺序不影响判题。）请至少用列表、字典、集合推导式各一次。只定义函数，不需要输出。""",
        solution=r"""def word_report(words):
    return {
        "long_words": [word for word in words if len(word) >= 5],
        "lengths": {word: len(word) for word in words},
        "initials": {word[0] for word in words},
    }
""",
        hints=[
            "分别用三种推导式生成三个值，最后放进一个字典 return；列表推导式要保留原顺序。",
            "三种推导式的骨架分别是 `[w for w in words if 条件]`、`{w: len(w) for w in words}`、`{w[0] for w in words}`；列表的条件是单词长度大于等于 5。",
            "检查键名和数据类型：long_words 是列表、lengths 是字典、initials 是集合；判断条件是长度大于等于 5；不要修改传入的 words。",
        ],
        tests=[
            a(
                "完整单词报告",
                """
                words = ["apple", "kiwi", "banana", "fig", "cherry"]
                assert word_report(words) == {
                    "long_words": ["apple", "banana", "cherry"],
                    "lengths": {"apple": 5, "kiwi": 4, "banana": 6, "fig": 3, "cherry": 6},
                    "initials": {"a", "k", "b", "f", "c"},
                }
                """,
            ),
            a(
                "没有长单词",
                """
                assert word_report(["a", "be", "cat"]) == {
                    "long_words": [],
                    "lengths": {"a": 1, "be": 2, "cat": 3},
                    "initials": {"a", "b", "c"},
                }
                """,
            ),
            a(
                "空列表",
                'assert word_report([]) == {"long_words": [], "lengths": {}, "initials": set()}',
            ),
            a(
                "不修改原列表",
                """
                words = ["delta", "echo"]
                report = word_report(words)
                assert report["long_words"] == ["delta"]
                assert report["lengths"] == {"delta": 5, "echo": 4}
                assert report["initials"] == {"d", "e"}
                assert words == ["delta", "echo"]
                """,
            ),
        ],
    ),
    L(
        10,
        6,
        "装饰器：给函数加一点魔法",
        "写 double_result 装饰器，让被装饰函数的返回值翻倍",
        3,
        ["装饰器", "闭包", "@ 语法", "*args/**kwargs"],
        lesson=r"""## 在不改原函数的前提下增强功能

装饰器本身是一个函数：它接收一个函数，返回一个包装后的新函数。把 `@装饰器名` 写在函数定义上方，就会自动完成这个包装：

```python
def shout(func):
    def wrapped(*args, **kwargs):
        return func(*args, **kwargs) + "!"
    return wrapped

@shout
def say(name):
    return "hi, " + name

print(say("Ada"))   # hi, Ada!
```

- `@shout` 等价于在定义 `say` 后写 `say = shout(say)`。
- 包装函数用 `*args, **kwargs` 接收调用时传入的参数，再原样转发给原函数。
- 装饰器必须返回包装后的函数；不要在装饰器里直接调用原函数并返回结果（除非你明确想那样做）。
- 多层装饰器会从最靠近函数的那个开始包装；初学阶段先掌握单层装饰器。
""",
        task=r"""请定义装饰器函数 `double_result(func)`：

- 它接收一个函数 `func`，返回一个新的包装函数。
- 调用包装函数时，先用调用时传入的所有位置参数和关键字参数调用 `func`，再把 `func` 的返回值乘以 2 返回。
- 原函数可以是任意接受位置参数和关键字参数的函数；不要改变原函数本身。

只需要定义装饰器。判题会自己写被装饰的函数，例如：

```python
@double_result
def add(a, b):
    return a + b
```

此时 `add(2, 3)` 应返回 `10`。不要输出任何内容。""",
        solution=r"""def double_result(func):
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs) * 2

    return wrapper
""",
        hints=[
            "装饰器要写三层：外层接收 func，内层包装函数接收调用参数、调用 func 并把结果乘 2 返回，外层最后返回这个包装函数。",
            "内层可以写 `def wrapped(*args, **kwargs):`，用 `func(*args, **kwargs)` 调用原函数；外层返回的是 `wrapped`，不是 `wrapped()`。",
            "检查没有丢掉关键字参数和默认参数；不要修改原函数的代码；装饰器本身不要加括号调用；被装饰函数的返回值应该是原来的 2 倍。",
        ],
        tests=[
            a(
                "两个位置参数",
                """
                @double_result
                def add(a, b):
                    return a + b
                assert add(2, 3) == 10
                """,
            ),
            a(
                "返回 0 与负数",
                """
                @double_result
                def plus_one(n):
                    return n + 1
                assert plus_one(4) == 10
                assert plus_one(-1) == 0
                """,
            ),
            a(
                "关键字参数与默认参数",
                """
                @double_result
                def area(width, height=3):
                    return width * height
                assert area(2) == 12
                assert area(2, height=5) == 20
                """,
            ),
            a(
                "没有参数的函数",
                """
                @double_result
                def answer():
                    return 21
                assert answer() == 42
                """,
            ),
            a(
                "叠加两层装饰器",
                """
                @double_result
                @double_result
                def identity(x):
                    return x
                assert identity(5) == 20
                """,
            ),
        ],
    ),
    L(
        10,
        7,
        "JSON 数据交换",
        "用 json.dumps 和 json.loads 在字符串与 Python 对象之间转换",
        2,
        ["json", "json.dumps", "json.loads", "ensure_ascii"],
        lesson=r"""## 字符串与数据结构的往返

JSON 是一种常见的文本数据格式，Python 的 `json` 模块可以在 JSON 文本和 Python 对象之间转换：

```python
import json

payload = {"user": "nova", "scores": [3, 7], "active": False}
text = json.dumps(payload, ensure_ascii=False, sort_keys=True)
print(text)      # {"active": false, "scores": [3, 7], "user": "nova"}

data = json.loads(text)
print(data["user"])              # nova
print(type(data["scores"]))      # <class 'list'>
```

- `json.dumps(对象)` 把 Python 对象转成 JSON 字符串；`json.loads(字符串)` 把 JSON 字符串转回 Python 对象。
- `ensure_ascii=False` 让中文原样输出；`sort_keys=True` 让对象键按字母序排列，输出更稳定。
- JSON 的 `true`/`false`/`null` 在 Python 中对应 `True`/`False`/`None`。
- 读取和写入文件时，也可以用 `json.dump` / `json.load` 搭配文件对象。
""",
        task=r"""请定义两个函数：

1. `to_json(data)`：用 `json.dumps` 把 `data` 转成 JSON 字符串，要求 `ensure_ascii=False`、`sort_keys=True`；不要额外加缩进或换行。
2. `from_json(text)`：用 `json.loads` 把 JSON 字符串转回 Python 对象并返回。

只定义函数，不需要输出。例如：

```text
to_json({"name": "阿星", "scores": [90, 85], "active": True})
-> '{"active": true, "name": "阿星", "scores": [90, 85]}'
```

注意：判题会比较字符串的精确格式。""",
        solution=r"""import json


def to_json(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True)


def from_json(text):
    return json.loads(text)
""",
        hints=[
            "在文件开头 `import json`；`to_json` 里调用 `json.dumps` 并传上两个关键字参数；`from_json` 里直接 `return json.loads(text)`。",
            "`json.dumps(data, ensure_ascii=False, sort_keys=True)`；不要只处理某个固定字段；`from_json` 不需要再做额外转换。",
            "检查中文是否原样输出（没有变成 Unicode 转义序列）；键是否按字母排序；布尔值和 None 在 JSON 中会变成小写 true/false/null，不要手动替换。",
        ],
        tests=[
            a(
                "对象转 JSON 再转回",
                """
                data = {"name": "小满", "age": 16, "tags": ["python", "闯关"]}
                text = to_json(data)
                assert text == '{"age": 16, "name": "小满", "tags": ["python", "闯关"]}'
                assert from_json(text) == data
                """,
            ),
            a(
                "键排序与布尔值",
                """
                assert to_json({"b": [1, 2], "a": True}) == '{"a": true, "b": [1, 2]}'
                assert from_json('{"b": [1, 2], "a": true}') == {"a": True, "b": [1, 2]}
                """,
            ),
            a("中文不转义", 'assert to_json({"城市": "杭州"}) == \'{"城市": "杭州"}\''),
            a(
                "null 与 false",
                """
                assert from_json('{"ok": true, "value": null}') == {"ok": True, "value": None}
                assert to_json({"ok": False, "value": None}) == '{"ok": false, "value": null}'
                """,
            ),
            a(
                "列表与字符串",
                """
                assert to_json([3, "x", None]) == '[3, "x", null]'
                assert from_json('["a", 1]') == ["a", 1]
                """,
            ),
        ],
    ),
    L(
        10,
        8,
        "倒计时迭代器",
        "实现 Countdown 的 __iter__ 与 __next__，用 StopIteration 结束迭代",
        3,
        ["迭代器协议", "__iter__", "__next__", "StopIteration"],
        lesson=r"""## 自己写一个能被 for 遍历的对象

只要一个对象提供 `__iter__` 和 `__next__`，它就能被 `for` 循环和 `list()` 使用：

```python
class Ramp:
    def __init__(self, limit):
        self.current = 0
        self.limit = limit

    def __iter__(self):
        return self

    def __next__(self):
        if self.current >= self.limit:
            raise StopIteration
        self.current += 5
        return self.current

ramp = Ramp(20)
print(list(ramp))   # [5, 10, 15, 20]
```

- `__iter__` 通常返回 `self`，表示迭代器就是对象本身。
- `__next__` 每次返回一个值；没有更多值时必须 `raise StopIteration`，`for` 循环会据此结束。
- 迭代器通常只能遍历一次，遍历完后再调用 `next()` 仍会抛出 `StopIteration`。
- 注意先检查是否结束、再修改状态，避免返回多余的值。
""",
        task=r"""请定义类 `Countdown`：

- 构造方法 `Countdown(start)` 保存起始值，并维护迭代过程中的当前值。
- `__iter__(self)` 返回 `self`。
- `__next__(self)` 依次返回从 `start` 开始的倒计时整数：`start, start-1, ..., 1`；当没有下一个值时，抛出 `StopIteration`。
- 如果 `start <= 0`，第一次调用 `next()` 就抛出 `StopIteration`。
- 同一个迭代器反复调用 `next()` 时状态要连续，不能每次从 `start` 重新开始。

只定义类，不需要输出。例如 `list(Countdown(3))` 返回 `[3, 2, 1]`，`list(Countdown(0))` 返回 `[]`。""",
        solution=r"""class Countdown:
    def __init__(self, start):
        self.start = start
        self.current = start

    def __iter__(self):
        return self

    def __next__(self):
        if self.current <= 0:
            raise StopIteration
        value = self.current
        self.current -= 1
        return value
""",
        hints=[
            "在构造函数里保存起始值并设置当前值；`__next__` 里先判断是否已经到 0，没有值时 `raise StopIteration`，否则返回当前值并让当前值减 1。",
            "`__iter__` 直接 `return self`；`__next__` 要更新 self 上的状态；抛出的异常名是 `StopIteration`（区分大小写）。",
            "检查 start=0 或负数时第一次 next 就停止；连续 next 的结果是 start、start-1；list() 能遍历且耗尽后不会重新开始。",
        ],
        tests=[
            a(
                "正常倒计时",
                """
                assert list(Countdown(3)) == [3, 2, 1]
                assert list(Countdown(1)) == [1]
                """,
            ),
            a(
                "0 与负数",
                """
                assert list(Countdown(0)) == []
                assert list(Countdown(-2)) == []
                """,
            ),
            a(
                "迭代器协议",
                """
                c = Countdown(2)
                assert iter(c) is c
                assert next(c) == 2
                assert next(c) == 1
                try:
                    next(c)
                    raise AssertionError("耗尽后应抛出 StopIteration")
                except StopIteration:
                    pass
                """,
            ),
            a(
                "耗尽后再次调用",
                """
                c = Countdown(1)
                assert list(c) == [1]
                try:
                    next(c)
                    raise AssertionError("耗尽后应继续抛出 StopIteration")
                except StopIteration:
                    pass
                """,
            ),
        ],
    ),
    L(
        10,
        9,
        "单词侦探：文件词频统计",
        "写入并读回 words.txt，统计词频并按次数排序输出",
        3,
        ["文件读写", "词频统计", "字典", "sorted(key=...)", "综合"],
        lesson=r"""## 文件、字典与排序

词频类问题通常分成几步：先把文本存入文件，再读回来，用字典记录每个元素的出现次数，最后按题目要求排序。

```python
colors = {}
for color in ["red", "blue", "red"]:
    colors[color] = colors.get(color, 0) + 1
print(colors)   # {'red': 2, 'blue': 1}
```

- 文件用 `with open(文件名, "w", encoding="utf-8") as f` 写入；再用 `"r"` 模式读回，`with` 会自动关闭文件。
- 字典的 `get(键, 0)` 在键不存在时返回默认值 0；把计数写回同一个键，就能完成累加。
- `sorted()` 返回排好序的新列表；它支持 `key=` 参数来自定义排序依据。
- 如果输出有并列规则，需要把规则完整写进排序依据，不能依赖字典的遍历顺序。
- 打开文件时要指定编码，处理中文时尤其重要。
""",
        task=r"""请读入一行英文文本（只含小写字母和空格，至少有一个单词），然后：

1. 用 `with open("words.txt", "w", encoding="utf-8")` 把这一行写入 `words.txt`（末尾写一个换行）；
2. 再用 `with open("words.txt", "r", encoding="utf-8")` 读回文件内容；
3. 按空白把内容切成单词，统计每个单词出现的次数；
4. 每个单词输出一行，格式为 `单词:次数`，按次数从高到低排序；次数相同时，按单词的字母顺序升序排序。

不要给 `input()` 加提示语。例如输入 `cat dog cat`，输出：

```text
cat:2
dog:1
```""",
        solution=r"""line = input()

with open("words.txt", "w", encoding="utf-8") as f:
    f.write(line + "\n")

with open("words.txt", "r", encoding="utf-8") as f:
    text = f.read()

counts = {}
for word in text.split():
    counts[word] = counts.get(word, 0) + 1

for word, count in sorted(counts.items(), key=lambda item: (-item[1], item[0])):
    print(f"{word}:{count}")
""",
        hints=[
            "先把读入的一行写进文件，再读回并用 split() 切词；用一个字典累计次数，最后排序输出。",
            "累计次数用 `counts[word] = counts.get(word, 0) + 1`；排序用 `sorted(counts.items(), key=lambda item: (-item[1], item[0]))`；输出用 f-string 写成 `单词:次数`。",
            '检查写入和读取都指定了文件名 words.txt 和 `encoding="utf-8"`；每行输出一个单词；次数降序、并列时字母升序；不要漏掉任何单词。',
        ],
        tests=[
            t(
                "三个单词排序",
                "apple:3\nbanana:2\ncherry:1",
                input="apple banana apple cherry banana apple\n",
            ),
            t("并列按字母排序", "cat:1\ndog:1", input="cat dog\n"),
            t("只有一个单词", "solo:1", input="solo\n"),
            t(
                "两个并列第一",
                "alpha:2\nzeta:2\nbeta:1",
                input="zeta alpha alpha beta zeta\n",
            ),
            a(
                "确认 words.txt 中的内容",
                """
                with open("words.txt", "r", encoding="utf-8") as check_file:
                    assert check_file.read().split() == ["red", "blue", "red"]
                """,
                input="red blue red\n",
            ),
        ],
        needs_input=True,
    ),
    L(
        10,
        10,
        "成绩管理系统：类、字典与异常综合",
        "实现 StudentNotFoundError 和 GradeBook，完成成绩录入、平均分、最高分与异常校验",
        3,
        ["综合", "类", "字典", "自定义异常", "raise"],
        lesson=r"""## 用异常表达“不能继续”

在管理系统里，遇到不合法的操作时，可以主动 `raise` 异常，让调用者决定怎么处理。自定义异常只需继承 `Exception`：

```python
class SeatTakenError(Exception):
    pass

class Seating:
    def __init__(self):
        self.seats = {}

    def reserve(self, seat):
        if seat in self.seats:
            raise SeatTakenError(f"座位 {seat} 已被占用")
        self.seats[seat] = True

    def release(self, seat):
        if seat not in self.seats:
            raise KeyError(f"座位 {seat} 未被预订")
        del self.seats[seat]

seating = Seating()
seating.reserve("A1")
try:
    seating.reserve("A1")
except SeatTakenError:
    print("这个座位已经有人了")
```

- 自定义异常：`class MyError(Exception): pass`，之后就可以 `raise MyError(...)`。
- 在方法里先检查条件，不满足时抛出合适的异常；调用者用 `try/except` 捕获。
- 字典适合保存“名字 → 数据”的映射；更新列表前先确认键是否存在。
- 一个方法里有多条规则时，把校验写在修改数据之前，避免状态被改到一半。
""",
        task=r"""请实现成绩管理系统：

1. 自定义异常类 `StudentNotFoundError`，继承 `Exception`。
2. 类 `GradeBook`：
   - 构造方法 `__init__(self)` 创建字典 `self.scores`，把学生姓名映射到成绩列表，一开始为空。
   - `add_student(self, name)`：如果 `name` 已经在 `scores` 中，抛出 `ValueError`；否则用空列表创建该学生的记录。返回 `None`。
   - `add_score(self, name, score)`：
     - 如果学生不存在，抛出 `StudentNotFoundError`；
     - 如果 `score` 不是 0 到 100 之间的整数（含 0 和 100），抛出 `ValueError`；
     - 否则把成绩追加到该学生的成绩列表，返回 `None`。
   - `average(self, name)`：
     - 如果学生不存在，抛出 `StudentNotFoundError`；
     - 如果该学生还没有成绩，抛出 `ValueError`；
     - 否则返回平均分（`sum(self.scores[name]) / len(self.scores[name])`，浮点数）。
   - `top_student(self)`：
     - 在所有至少有一条成绩的学生中，返回平均分最高的学生姓名；
     - 平均分并列时，返回姓名中按 Python 字符串比较最小的那个；
     - 如果没有任何学生有成绩，返回 `None`。""",
        solution=r"""class StudentNotFoundError(Exception):
    pass


class GradeBook:
    def __init__(self):
        self.scores = {}

    def add_student(self, name):
        if name in self.scores:
            raise ValueError("学生已存在")
        self.scores[name] = []

    def add_score(self, name, score):
        if name not in self.scores:
            raise StudentNotFoundError(name)
        if not isinstance(score, int) or score < 0 or score > 100:
            raise ValueError("成绩必须是 0 到 100 的整数")
        self.scores[name].append(score)

    def average(self, name):
        if name not in self.scores:
            raise StudentNotFoundError(name)
        scores = self.scores[name]
        if not scores:
            raise ValueError("该学生还没有成绩")
        return sum(scores) / len(scores)

    def top_student(self):
        best = None
        for name, scores in self.scores.items():
            if not scores:
                continue
            avg = sum(scores) / len(scores)
            if best is None or avg > best[1] or (avg == best[1] and name < best[0]):
                best = (name, avg)
        return None if best is None else best[0]
""",
        hints=[
            "先定义异常类；GradeBook 用字典把姓名映射到成绩列表。每个方法先检查学生是否存在、成绩是否合法，再修改数据。",
            "抛异常用 `raise StudentNotFoundError(...)`、`raise ValueError(...)`；平均分用 `sum(...) / len(...)`；`top_student` 可以遍历 scores 中非空列表，取平均分最高者，并列时按姓名比较。",
            "检查未知学生调用 add_score 和 average 都抛出 StudentNotFoundError；重复 add_student、非法分数、无成绩求平均都抛出 ValueError；无人有成绩时 top_student 返回 None；add_student 和 add_score 成功时返回 None。",
        ],
        tests=[
            a(
                "基础流程",
                """
                book = GradeBook()
                assert book.add_student("Ada") is None
                assert book.add_student("Ben") is None
                assert book.add_score("Ada", 90) is None
                assert book.add_score("Ada", 80) is None
                assert book.add_score("Ben", 70) is None
                assert book.scores == {"Ada": [90, 80], "Ben": [70]}
                assert isinstance(book.scores, dict)
                assert book.average("Ada") == 85.0
                assert isinstance(book.average("Ben"), float)
                assert book.top_student() == "Ada"
                """,
            ),
            a(
                "边界分数与并列",
                """
                book = GradeBook()
                book.add_student("Ada")
                book.add_student("Ben")
                book.add_score("Ada", 100)
                book.add_score("Ben", 100)
                assert book.average("Ada") == 100.0
                assert book.top_student() == "Ada"
                assert book.add_score("Ada", 0) is None
                assert book.scores["Ada"] == [100, 0]
                assert book.top_student() == "Ben"
                """,
            ),
            a(
                "未知学生",
                """
                book = GradeBook()
                book.add_student("Ada")
                try:
                    book.add_score("Ghost", 80)
                    raise AssertionError("未知学生应抛出 StudentNotFoundError")
                except StudentNotFoundError:
                    pass
                try:
                    book.average("Ghost")
                    raise AssertionError("未知学生应抛出 StudentNotFoundError")
                except StudentNotFoundError:
                    pass
                """,
            ),
            a(
                "非法分数与重复学生",
                """
                book = GradeBook()
                book.add_student("Ada")
                for bad in (-1, 101):
                    try:
                        book.add_score("Ada", bad)
                        raise AssertionError("非法分数应抛出 ValueError")
                    except ValueError:
                        pass
                assert book.scores["Ada"] == []
                book.add_student("Ben")
                try:
                    book.add_student("Ben")
                    raise AssertionError("重复添加应抛出 ValueError")
                except ValueError:
                    pass
                """,
            ),
            a(
                "没有成绩的情况",
                """
                book = GradeBook()
                assert book.top_student() is None
                book.add_student("Ada")
                assert book.top_student() is None
                try:
                    book.average("Ada")
                    raise AssertionError("没有成绩时 average 应抛出 ValueError")
                except ValueError:
                    pass
                """,
            ),
        ],
    ),
]
