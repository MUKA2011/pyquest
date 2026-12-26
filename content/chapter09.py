"""Chapter 9 — 对象城堡 · 面向对象 (10 levels).

Levels 81-90.  Every task names the classes, constructor signature, methods and
return values so assertions can be written precisely.
"""
from content._common import L, a

LEVELS = [
    L(
        9,
        1,
        "第一座城堡：类与对象",
        "用 class 定义 Book 类，并在 __init__ 中保存 title 与 author",
        1,
        ["class", "对象", "__init__", "self"],
        lesson=r"""## 从类到对象

类（class）是一张“图纸”，对象是按图纸造出来的具体实例：

```python
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

p = Point(3, 5)
print(p.x, p.y)     # 3 5
```

- `class 类名:` 定义类，类名习惯用大驼峰（每个单词首字母大写）。
- `__init__` 是构造方法，创建对象时自动调用；`self` 代表正在创建的那个对象。
- `self.x = x` 把参数保存为这个对象的实例属性。
- 创建对象时写 `类名(参数...)`；每个对象都有自己的一份实例属性。
""",
        task=r"""请定义类 `Book`：

- 构造方法接收 `title`（书名）和 `author`（作者）。
- 用实例属性 `title` 和 `author` 保存这两个值。
- 不需要定义其他方法，也不需要输出。

判题会创建 `Book` 对象并检查属性。例如 `b = Book("小王子", "圣埃克苏佩里")` 之后，`b.title` 是 `"小王子"`，`b.author` 是 `"圣埃克苏佩里"`。""",
        solution=r"""class Book:
    def __init__(self, title, author):
        self.title = title
        self.author = author
""",
        hints=[
            "用 `class Book:` 定义类，再写一个 `__init__` 方法；参数里除了 self 还要有 title、author。",
            "在 `__init__` 里通过 `self.title = title`、`self.author = author` 保存属性；注意缩进和 self。",
            "检查类名大小写、构造参数顺序 title 在前 author 在后；不要用 print 代替赋值，也不需要自己实例化（但可以自行测试）。",
        ],
        tests=[
            a(
                "创建一本书",
                """
                b = Book("三体", "刘慈欣")
                assert b.title == "三体"
                assert b.author == "刘慈欣"
                """,
            ),
            a(
                "两个对象的属性互不影响",
                """
                first = Book("A", "甲")
                second = Book("B", "乙")
                assert first.title == "A" and first.author == "甲"
                assert second.title == "B" and second.author == "乙"
                """,
            ),
            a(
                "类与实例",
                """
                b = Book("X", "作者")
                assert isinstance(b, Book)
                assert Book("X", "作者") is not b
                """,
            ),
        ],
    ),
    L(
        9,
        2,
        "会说话的书：实例方法",
        "为 Book 添加 summary() 和 is_long() 方法，理解 self 与实例属性",
        2,
        ["实例方法", "self", "属性", "条件表达式"],
        lesson=r"""## 让对象拥有行为

定义在类里的函数叫方法；它的第一个参数通常写 `self`，用来访问这个对象自己的属性：

```python
class Wallet:
    def __init__(self, owner, amount=0):
        self.owner = owner
        self.amount = amount

    def add(self, value):
        self.amount += value
        return self.amount

    def is_empty(self):
        return self.amount == 0

w = Wallet("小北", 20)
print(w.add(5))      # 25
print(w.is_empty())  # False
```

- 方法体里用 `self.属性名` 读取或修改实例属性。
- 调用方法时不需要手动传 self，Python 会自动把对象传进去。
- 方法可以返回值，也可以修改对象的状态；两者都要在函数里写清楚。
""",
        task=r"""请定义类 `Book`：

- 构造方法 `__init__(self, title, author, pages)` 保存三个实例属性：`title`、`author`、`pages`。
- 方法 `summary(self)` 返回字符串：`《title》由author编写，共pages页。`
- 方法 `is_long(self)` 返回布尔值：`pages >= 300` 时为 `True`，否则为 `False`。
- 不需要输出。

例如 `Book("三体", "刘慈欣", 302).summary()` 应返回 `《三体》由刘慈欣编写，共302页。`。""",
        solution=r"""class Book:
    def __init__(self, title, author, pages):
        self.title = title
        self.author = author
        self.pages = pages

    def summary(self):
        return f"《{self.title}》由{self.author}编写，共{self.pages}页。"

    def is_long(self):
        return self.pages >= 300
""",
        hints=[
            "在构造函数中保存三个属性，再写两个方法；`summary` 用 f-string 拼出句子，`is_long` 用一个比较表达式。",
            "`summary` 里的书名、作者、页数都要从 `self` 上取；`is_long` 可以写成 `return self.pages >= 300`；所有方法都在 class 里并保持缩进。",
            "检查返回句子的标点（书名号、《》、由、编写、，共、句号）；`is_long` 要返回 True/False，不要返回字符串；修改 `pages` 后结果应随之变化。",
        ],
        tests=[
            a(
                "长书",
                """
                book = Book("三体", "刘慈欣", 302)
                assert book.summary() == "《三体》由刘慈欣编写，共302页。"
                assert book.is_long() is True
                """,
            ),
            a(
                "短书",
                """
                book = Book("小王子", "圣埃克苏佩里", 120)
                assert book.summary() == "《小王子》由圣埃克苏佩里编写，共120页。"
                assert book.is_long() is False
                """,
            ),
            a(
                "300 页边界",
                """
                book = Book("边界之书", "某作者", 299)
                assert book.is_long() is False
                book.pages = 300
                assert book.is_long() is True
                """,
            ),
            a(
                "属性保存正确",
                """
                book = Book("A", "B", 10)
                assert (book.title, book.author, book.pages) == ("A", "B", 10)
                """,
            ),
        ],
    ),
    L(
        9,
        3,
        "图书馆的藏书计数",
        "用类变量 total 统计 Book 创建了多少个实例",
        2,
        ["类变量", "实例属性", "class"],
        lesson=r"""## 所有对象共享的数据

类变量定义在类里、方法外面，会被这个类的所有实例共享：

```python
class Lamp:
    made = 0

    def __init__(self, color):
        self.color = color
        Lamp.made += 1

a = Lamp("白")
b = Lamp("黄")
print(a.color, b.color)   # 白 黄
print(Lamp.made)          # 2
```

- 通过 `类名.变量名` 修改类变量，例如 `Lamp.made += 1`。
- 通过 `self.made` 修改时，往往会在该实例上新建一个同名实例属性，而不是修改类变量，要特别小心。
- 类变量适合存“所有实例共享的计数、配置”等信息；每个对象各自不同的数据用实例属性。
""",
        task=r"""请定义类 `Book`：

- 类变量 `total` 初始为 `0`，表示一共创建过多少本书。
- 构造方法接收 `title`，把它保存为实例属性 `title`。
- 每创建一个 `Book` 对象，`Book.total` 就加 1。
- 不需要其他方法或输出。

判题会在创建对象后检查 `Book.total` 和每个对象的 `title`。""",
        solution=r"""class Book:
    total = 0

    def __init__(self, title):
        self.title = title
        Book.total += 1
""",
        hints=[
            "在类里、方法外面写 `total = 0`；构造函数里给 `self.title` 赋值，并通过类名修改 total。",
            "使用 `Book.total += 1`（而不是 `self.total += 1`）来更新共享计数。",
            "检查初始值是 0，每创建一个对象 total 只加 1；title 属于每个对象，total 属于类；不要把 total 重置为 0。",
        ],
        tests=[
            a(
                "初始计数与第一本书",
                """
                assert Book.total == 0
                book = Book("甲")
                assert Book.total == 1
                assert book.title == "甲"
                """,
            ),
            a(
                "创建两本书",
                """
                first = Book("甲")
                second = Book("乙")
                assert Book.total == 2
                assert first.total == 2
                assert first.title == "甲" and second.title == "乙"
                """,
            ),
            a(
                "创建三本书",
                """
                Book("1")
                Book("2")
                Book("3")
                assert Book.total == 3
                """,
            ),
        ],
    ),
    L(
        9,
        4,
        "继承：自行车也是车",
        "定义 Vehicle 基类和 Bicycle 子类，复用父类的构造方法与方法",
        2,
        ["继承", "子类", "isinstance", "方法复用"],
        lesson=r"""## 站在父类的肩膀上

子类可以继承父类的属性和方法，只需在类名后面的括号里写父类：

```python
class Device:
    def __init__(self, name):
        self.name = name

    def start(self):
        return self.name + " 启动了"

class Fan(Device):
    def blow(self):
        return "呼呼"

fan = Fan("小风扇")
print(fan.start())   # 小风扇 启动了
print(fan.blow())    # 呼呼
print(isinstance(fan, Device))  # True
```

- `class 子类(父类):` 表示继承；子类自动拥有父类的方法。
- 子类没有定义 `__init__` 时，会直接使用父类的 `__init__`。
- `isinstance(对象, 类)` 判断对象是否是该类（或子类）的实例。
""",
        task=r"""请定义两个类：

1. 类 `Vehicle`：
   - 构造方法 `__init__(self, brand, wheels)` 保存实例属性 `brand`、`wheels`。
   - 方法 `describe(self)` 返回字符串：`<brand>有<wheels>个轮子`。
2. 子类 `Bicycle(Vehicle)`：
   - 不定义自己的 `__init__`，直接继承父类的构造方法。
   - 方法 `ring(self)` 返回字符串 `叮铃铃`。

只定义类，不需要输出。例如 `Bicycle("永久", 2).describe()` 应返回 `永久有2个轮子`。""",
        solution=r"""class Vehicle:
    def __init__(self, brand, wheels):
        self.brand = brand
        self.wheels = wheels

    def describe(self):
        return f"{self.brand}有{self.wheels}个轮子"


class Bicycle(Vehicle):
    def ring(self):
        return "叮铃铃"
""",
        hints=[
            "先完整写出 Vehicle 的构造方法和 describe，再让 Bicycle 继承它；子类只需要加 ring 方法。",
            '继承写在类名后的括号里：`class Bicycle(Vehicle):`；因为不写 `__init__`，`Bicycle("永久", 2)` 会自动调用 Vehicle 的构造方法。',
            "检查 describe 返回的是字符串而不是 print 的结果；轮子数量是整数；Bicycle 不要重复定义 brand、wheels 的赋值。",
        ],
        tests=[
            a(
                "子类复用父类构造方法和属性",
                """
                bike = Bicycle("永久", 2)
                assert bike.brand == "永久"
                assert bike.wheels == 2
                assert bike.describe() == "永久有2个轮子"
                """,
            ),
            a(
                "isinstance 检查",
                """
                bike = Bicycle("凤凰", 2)
                assert isinstance(bike, Bicycle)
                assert isinstance(bike, Vehicle)
                """,
            ),
            a("子类自己的方法", 'assert Bicycle("飞鸽", 2).ring() == "叮铃铃"'),
            a("父类仍可独立使用", 'assert Vehicle("红旗", 4).describe() == "红旗有4个轮子"'),
        ],
    ),
    L(
        9,
        5,
        "升级的电子书：super()",
        "用 super() 复用父类构造方法和 summary，再补充音频时长",
        3,
        ["super()", "继承", "方法重写", "__init__"],
        lesson=r"""## 在子类里调用父类

子类需要扩展父类的构造方法或方法时，可以用 `super()` 调用父类的版本，避免重复代码：

```python
class Note:
    def __init__(self, text):
        self.text = text

    def preview(self):
        return "笔记：" + self.text

class PinnedNote(Note):
    def __init__(self, text, pinned_to):
        super().__init__(text)
        self.pinned_to = pinned_to

    def preview(self):
        return super().preview() + f"（置顶到 {self.pinned_to}）"

n = PinnedNote("复习函数", "书桌")
print(n.preview())   # 笔记：复习函数（置顶到 书桌）
```

- `super().__init__(...)` 调用父类的构造方法，先完成父类属性初始化。
- `super().方法名(...)` 调用父类的方法；如果父类方法返回字符串，可以把它拼进新字符串。
- 重写方法时，子类的参数列表和父类不一定完全相同，但返回值要符合题目要求。
""",
        task=r"""请定义两个类：

1. 类 `Book`：
   - 构造方法 `__init__(self, title, author, pages)` 保存实例属性 `title`、`author`、`pages`。
   - 方法 `summary(self)` 返回：`《title》由author编写，共pages页。`
2. 子类 `AudioBook(Book)`：
   - 构造方法 `__init__(self, title, author, pages, minutes)`，用 `super().__init__(title, author, pages)` 初始化父类属性，再保存 `self.minutes`。
   - 重写 `summary(self)`，返回父类 `summary()` 的结果后面接着 `音频时长<minutes>分钟。`。

例如 `AudioBook("三体", "刘慈欣", 302, 640).summary()` 应返回 `《三体》由刘慈欣编写，共302页。音频时长640分钟。`。只定义类，不需要输出。""",
        solution=r"""class Book:
    def __init__(self, title, author, pages):
        self.title = title
        self.author = author
        self.pages = pages

    def summary(self):
        return f"《{self.title}》由{self.author}编写，共{self.pages}页。"


class AudioBook(Book):
    def __init__(self, title, author, pages, minutes):
        super().__init__(title, author, pages)
        self.minutes = minutes

    def summary(self):
        return super().summary() + f"音频时长{self.minutes}分钟。"
""",
        hints=[
            "在 AudioBook 的构造函数开头调用父类构造函数，再设置 minutes；summary 里先调用父类 summary，再拼接音频时长。",
            "写法上 `super().__init__(...)` 只传父类需要的三个参数；`super().summary()` 返回前面那段文字，后面直接拼接音频时长。",
            "检查父类 summary 已经以句号结尾，拼接后中间不要少标点或多空格；AudioBook 也能用 isinstance 判断为 Book；构造函数参数顺序是 title、author、pages、minutes。",
        ],
        tests=[
            a(
                "父类属性与分钟数",
                """
                audio = AudioBook("三体", "刘慈欣", 302, 640)
                assert (audio.title, audio.author, audio.pages, audio.minutes) == ("三体", "刘慈欣", 302, 640)
                assert isinstance(audio, Book)
                """,
            ),
            a(
                "重写后的 summary",
                'assert AudioBook("三体", "刘慈欣", 302, 640).summary() == "《三体》由刘慈欣编写，共302页。音频时长640分钟。"',
            ),
            a(
                "另一本有声书",
                'assert AudioBook("小王子", "圣埃克苏佩里", 120, 90).summary() == "《小王子》由圣埃克苏佩里编写，共120页。音频时长90分钟。"',
            ),
            a("父类 summary 仍然可用", 'assert Book("A", "B", 10).summary() == "《A》由B编写，共10页。"'),
        ],
    ),
    L(
        9,
        6,
        "动物合唱团：多态",
        "让 Dog、Cat、Duck 重写 speak()，用同一个函数调用不同的行为",
        2,
        ["多态", "方法重写", "继承", "函数"],
        lesson=r"""## 同样的调用，不同的表现

多态是指：不同的对象可以通过相同的接口（同名方法）做出各自不同的响应。

```python
class Payment:
    def pay(self, amount):
        return f"支付 {amount} 元"

class WeChatPay(Payment):
    def pay(self, amount):
        return f"微信支付 {amount} 元"

def checkout(method, amount):
    return method.pay(amount)

print(checkout(Payment(), 30))      # 支付 30 元
print(checkout(WeChatPay(), 30))    # 微信支付 30 元
```

- 子类重写父类的方法后，调用 `对象.方法()` 会使用子类的版本。
- 把不同子类对象放进列表，用同一个循环调用同名方法，就是多态的常见用法。
- 调用方不需要知道对象的具体类型，只要它提供约定的方法。
""",
        task=r"""请定义下面这些类和函数：

1. 类 `Animal`：构造方法 `__init__(self, name)` 保存 `name`；方法 `speak(self)` 返回 `……`。
2. 三个子类 `Dog`、`Cat`、`Duck`：都不定义自己的 `__init__`，分别重写 `speak(self)`，返回 `汪汪`、`喵喵`、`嘎嘎`。
3. 函数 `animal_chorus(animals)`：接收一个由动物对象组成的列表（可能为空），依次调用每个对象的 `speak()`，把结果用**单个空格**连接成一个字符串返回；空列表返回空字符串。

只定义类和函数，不需要输出。例如传入一只狗和一只猫，应返回 `汪汪 喵喵`。""",
        solution=r"""class Animal:
    def __init__(self, name):
        self.name = name

    def speak(self):
        return "……"


class Dog(Animal):
    def speak(self):
        return "汪汪"


class Cat(Animal):
    def speak(self):
        return "喵喵"


class Duck(Animal):
    def speak(self):
        return "嘎嘎"


def animal_chorus(animals):
    sounds = []
    for animal in animals:
        sounds.append(animal.speak())
    return " ".join(sounds)
""",
        hints=[
            "先让三个子类都继承 Animal，只重写 speak；再写一个函数遍历列表，把每个对象 speak() 的返回值收集起来。",
            '连接字符串可以用 `" ".join(结果列表)`；遍历时可以先建立空列表，再用 append 收集。子类继承 Animal 后可以直接用 Animal 的构造函数。',
            "检查空列表要返回空字符串而不是空格；三个子类都没有重复写 __init__；连接符是一个空格；Animal.speak 返回中文省略号，别写成三个英文点。",
        ],
        tests=[
            a(
                "三种动物",
                'assert animal_chorus([Dog("小黄"), Cat("花卷"), Duck("嘎嘎")]) == "汪汪 喵喵 嘎嘎"',
            ),
            a("空列表", "assert animal_chorus([]) == \"\""),
            a(
                "各自的叫声",
                'assert Dog("小黄").speak() == "汪汪"\nassert Cat("花卷").speak() == "喵喵"\nassert Duck("嘎嘎").speak() == "嘎嘎"',
            ),
            a("父类默认叫声", 'assert Animal("无名").speak() == "……"'),
            a(
                "同一子类多对象",
                'assert animal_chorus([Cat("A"), Cat("B")]) == "喵喵 喵喵"',
            ),
        ],
    ),
    L(
        9,
        7,
        "向量加法：魔术方法",
        "为 Vector 实现 __str__、__add__、__eq__，让对象支持打印和运算",
        3,
        ["魔术方法", "__str__", "__add__", "__eq__"],
        lesson=r"""## 让对象融入 Python 的语法

名称前后各有两个下划线的方法叫魔术方法（特殊方法），它们会被 Python 在特定操作时自动调用：

```python
class Snack:
    def __init__(self, name, grams):
        self.name = name
        self.grams = grams

    def __str__(self):
        return f"{self.name}({self.grams}g)"

    def __add__(self, other):
        return Snack("混装", self.grams + other.grams)

a = Snack("薯片", 40)
b = Snack("饼干", 60)
print(a)                # 薯片(40g)
print(a + b)            # 混装(100g)
```

- `print(对象)` 会调用 `__str__`，它必须返回字符串。
- `a + b` 会调用 `a.__add__(b)`；通常应返回一个新对象，而不是修改原对象。
- `a == b` 会调用 `__eq__`；如果不知道对方类型，可以先判断再比较，避免访问不存在的属性。
- 常用的还有 `__len__`、`__repr__`、`__sub__` 等。
""",
        task=r"""请定义类 `Vector`：

- 构造方法 `Vector(x, y)` 保存两个实例属性 `x`、`y`。
- `__str__(self)` 返回字符串 `(x, y)`，括号里两个数用英文逗号加一个空格分隔，例如 `Vector(1, 2)` 的字符串结果是 `(1, 2)`。
- `__add__(self, other)` 返回一个新的 `Vector`，其 `x`、`y` 分别是两个对象的对应坐标之和；不要修改原对象。
- `__eq__(self, other)`：当 `other` 是 `Vector` 且 `x`、`y` 都相等时返回 `True`，否则返回 `False`（即使 `other` 是其他类型也返回 `False`，不能报错）。

只定义类，不需要输出。例如 `Vector(1, 2) + Vector(3, 4)` 的结果是一个 `Vector`，且 `str(...)` 为 `(4, 6)`。""",
        solution=r"""class Vector:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __str__(self):
        return f"({self.x}, {self.y})"

    def __add__(self, other):
        return Vector(self.x + other.x, self.y + other.y)

    def __eq__(self, other):
        if not isinstance(other, Vector):
            return False
        return self.x == other.x and self.y == other.y
""",
        hints=[
            "把 `__str__` 写成返回 f-string；`__add__` 里新建并返回一个 Vector，构造参数用两边的 x、y 相加；`__eq__` 先确认 other 是 Vector 再比较属性。",
            "判断类型可用 `isinstance(other, Vector)`；如果不成立直接 `return False`；`__str__` 的格式严格按 `f\"({self.x}, {self.y})\"`。",
            "检查 `__add__` 没有修改 self 或 other；等号比较时不要访问普通字符串的属性；返回值类型分别是字符串、Vector、布尔值。",
        ],
        tests=[
            a(
                "字符串格式",
                """
                assert str(Vector(1, 2)) == "(1, 2)"
                assert str(Vector(0, -5)) == "(0, -5)"
                """,
            ),
            a(
                "向量相加且不修改原对象",
                """
                v = Vector(1, 2)
                w = Vector(3, 4)
                total = v + w
                assert isinstance(total, Vector)
                assert (total.x, total.y) == (4, 6)
                assert total is not v and total is not w
                assert (v.x, v.y) == (1, 2) and (w.x, w.y) == (3, 4)
                """,
            ),
            a(
                "相等比较",
                """
                assert Vector(2, 3) == Vector(2, 3)
                assert Vector(2, 3) != Vector(2, 4)
                assert (Vector(2, 3) == "2, 3") is False
                """,
            ),
            a(
                "零向量",
                """
                assert str(Vector(1, 2) + Vector(3, 4)) == "(4, 6)"
                assert Vector(1, 2) + Vector(0, 0) == Vector(1, 2)
                """,
            ),
        ],
    ),
    L(
        9,
        8,
        "只读属性：温度计",
        "用 @property 定义只读的 fahrenheit 属性",
        3,
        ["@property", "只读属性", "round", "装饰器"],
        lesson=r"""## 像属性一样访问方法

`@property` 可以把一个方法变成“属性”，访问时不用加括号，但在方法内部仍可执行计算：

```python
class Circle:
    def __init__(self, radius):
        self.radius = radius

    @property
    def diameter(self):
        return self.radius * 2

c = Circle(5)
print(c.diameter)   # 10
```

- `@property` 写在方法定义上一行；访问 `对象.属性名` 时会自动调用方法。
- 如果没有定义 setter，这个属性是只读的：对它赋值会抛出 `AttributeError`。
- 需要允许修改时，可以再定义 `@属性名.setter`；同一个属性名用在 setter 方法上。
- 属性名通常不加下划线，读起来和普通属性一样。
""",
        task=r"""请定义类 `Temperature`：

- 构造方法 `__init__(self, celsius=0)` 保存实例属性 `celsius`（摄氏度）。
- 用 `@property` 定义只读属性 `fahrenheit`，返回华氏度：`round(self.celsius * 9 / 5 + 32, 1)`，保留 1 位小数。
- 不要为 `fahrenheit` 定义 setter，因此对它赋值应当产生 `AttributeError`。
- 不需要输出。

例如 `Temperature(0).fahrenheit` 应返回 `32.0`，`Temperature(100).fahrenheit` 应返回 `212.0`。""",
        solution=r"""class Temperature:
    def __init__(self, celsius=0):
        self.celsius = celsius

    @property
    def fahrenheit(self):
        return round(self.celsius * 9 / 5 + 32, 1)
""",
        hints=[
            "在类里写一个名为 `fahrenheit` 的方法，在它上面加 `@property`，方法返回换算并 round 的结果；只定义 getter，不定义 setter。",
            "换算公式是“摄氏度 × 9 ÷ 5 + 32”；注意构造函数参数有默认值 0，方法要带 `self`。",
            "检查访问时不加括号（判题写的是 `.fahrenheit` 而不是 `.fahrenheit()`）；对属性赋值是否被拒绝；37 度要得到 98.6，−40 度要得到 −40.0。",
        ],
        tests=[
            a(
                "常见温度",
                """
                assert Temperature(0).fahrenheit == 32.0
                assert Temperature(100).fahrenheit == 212.0
                assert Temperature().fahrenheit == 32.0
                """,
            ),
            a(
                "小数与负温度",
                """
                assert Temperature(37).fahrenheit == 98.6
                assert Temperature(-40).fahrenheit == -40.0
                """,
            ),
            a("celsius 属性", "assert Temperature(25).celsius == 25"),
            a(
                "只读属性",
                """
                t = Temperature(10)
                try:
                    t.fahrenheit = 50
                    raise AssertionError("fahrenheit 应该是只读属性")
                except AttributeError:
                    pass
                """,
            ),
        ],
    ),
    L(
        9,
        9,
        "图形军团：继承与多态综合",
        "组合 Shape、Rectangle、Square 与统计函数，复习继承、super() 和多态",
        3,
        ["综合", "继承", "super()", "多态", "max(key=...)"],
        lesson=r"""## 把对象放进列表里统一处理

当不同子类都实现了同名方法时，可以把对象放进列表里，用循环或内置函数统一处理：

```python
class Parcel:
    def weight(self):
        return 0

class SmallParcel(Parcel):
    def __init__(self, kg):
        self.kg = kg

    def weight(self):
        return self.kg

def total_weight(items):
    return sum(item.weight() for item in items)

print(total_weight([SmallParcel(1.5), SmallParcel(2)]))   # 3.5
```

- 统一通过方法名调用，不关心具体是哪个子类，这就是多态的好处。
- `max(列表, key=lambda x: x.方法())` 可以按对象的方法返回值选出最大者。
- 子类可以用 `super()` 复用父类的构造方法，避免重复赋值。
""",
        task=r"""请定义以下类和函数：

1. 类 `Shape`：方法 `area(self)` 返回 `0`。
2. 类 `Rectangle(Shape)`：
   - 构造方法 `__init__(self, width, height)` 保存 `self.width`、`self.height`。
   - 方法 `area(self)` 返回 `width * height`。
3. 类 `Square(Rectangle)`：
   - 构造方法 `__init__(self, side)`，用 `super().__init__(side, side)` 初始化父类。
   - 不重写 `area`，直接继承 `Rectangle` 的版本。
4. 函数 `total_area(shapes)`：返回列表中所有图形 `area()` 的总和；空列表返回 `0`。
5. 函数 `largest(shapes)`：返回 `area()` 最大的图形对象；如果有并列，返回列表中最先出现的那个；列表非空。

只定义类和函数，不需要输出。例如 `total_area([Rectangle(2, 3), Square(2)])` 应返回 `10`。""",
        solution=r"""class Shape:
    def area(self):
        return 0


class Rectangle(Shape):
    def __init__(self, width, height):
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height


class Square(Rectangle):
    def __init__(self, side):
        super().__init__(side, side)


def total_area(shapes):
    total = 0
    for shape in shapes:
        total += shape.area()
    return total


def largest(shapes):
    return max(shapes, key=lambda shape: shape.area())
""",
        hints=[
            "让 Rectangle 继承 Shape，Square 继承 Rectangle；area 用多态调用。两个统计函数遍历列表，通过 `item.area()` 取得面积。",
            "Square 的构造函数写 `super().__init__(side, side)`；total_area 可以从 0 开始累加；largest 可以用 `max(shapes, key=lambda shape: shape.area())`，max 在并列时保留最先出现的。",
            "检查 `Shape().area()` 返回 0；Square 没有再次定义 area；空列表的 total_area 必须是 0；largest 返回的是对象本身而不是面积数字。",
        ],
        tests=[
            a(
                "面积计算",
                """
                assert Rectangle(3, 4).area() == 12
                assert Square(5).area() == 25
                """,
            ),
            a(
                "继承链与 super()",
                """
                square = Square(4)
                assert isinstance(square, Rectangle) and isinstance(square, Shape)
                assert square.width == 4 and square.height == 4
                """,
            ),
            a(
                "面积总和",
                """
                assert total_area([Rectangle(2, 3), Square(2), Shape()]) == 10
                assert total_area([]) == 0
                """,
            ),
            a(
                "最大图形",
                """
                first = Rectangle(2, 2)
                second = Square(3)
                third = Rectangle(1, 10)
                assert largest([first, second, third]) is third
                """,
            ),
            a(
                "并列时取先出现的",
                """
                first = Square(2)
                second = Rectangle(2, 2)
                assert largest([first, second]) is first
                """,
            ),
        ],
    ),
    L(
        9,
        10,
        "图书管理系统：类与对象综合",
        "实现 Book 与 Library，管理馆藏、借书、还书和可借书名",
        3,
        ["综合", "类", "列表", "__str__", "管理方法"],
        lesson=r"""## 先设计数据，再设计操作

做一个小型管理系统时，可以把它拆成“数据类”和“管理类”：

```python
class Member:
    def __init__(self, name, points):
        self.name = name
        self.points = points

    def __str__(self):
        return f"{self.name}（{self.points} 分）"

class Team:
    def __init__(self):
        self.members = []

    def add(self, member):
        for m in self.members:
            if m.name == member.name:
                return False
        self.members.append(member)
        return True

    def total_points(self):
        return sum(m.points for m in self.members)

team = Team()
team.add(Member("小岚", 8))
team.add(Member("阿拓", 5))
print(team.total_points())   # 13
```

- 管理类通常用一个列表或字典保存数据类的对象。
- 添加前先检查重复；借出、归还这类操作要明确返回 `True`/`False` 表示是否成功。
- `__str__` 决定打印对象时显示什么，要返回字符串，不能直接 print。
- 一个方法只做一件事，边界情况（找不到、数量为 0）要提前处理。
""",
        task=r"""请实现一个小型图书管理系统：

1. 类 `Book`：
   - 构造方法 `__init__(self, title, author, copies=1)` 保存 `title`、`author`、`copies`（可借本数）。
   - `__str__(self)` 返回：`《title》author（copies本）`。
2. 类 `Library`：
   - 构造方法 `__init__(self)` 创建实例属性 `books`，它是一个列表，按添加顺序保存 `Book` 对象。
   - `add_book(self, book)`：如果已有同名（`title` 相同）的书，不添加并返回 `False`；否则把 `book` 加到 `books` 末尾并返回 `True`。
   - `borrow(self, title)`：找到第一本同名书；如果它的 `copies` 大于 0，就减 1 并返回 `True`；如果找不到或可借本数已经是 0，返回 `False`。
   - `return_book(self, title)`：找到第一本同名书时，把 `copies` 加 1 并返回 `True`；找不到返回 `False`。
   - `total_copies(self)`：返回所有书的 `copies` 之和。
   - `available_titles(self)`：返回所有 `copies > 0` 的书名列表，按书名的字母顺序升序排列。

只定义类，不需要输出。注意：`add_book` 判断重名只看 `title`。""",
        solution=r"""class Book:
    def __init__(self, title, author, copies=1):
        self.title = title
        self.author = author
        self.copies = copies

    def __str__(self):
        return f"《{self.title}》{self.author}（{self.copies}本）"


class Library:
    def __init__(self):
        self.books = []

    def add_book(self, book):
        for existing in self.books:
            if existing.title == book.title:
                return False
        self.books.append(book)
        return True

    def borrow(self, title):
        for book in self.books:
            if book.title == title:
                if book.copies > 0:
                    book.copies -= 1
                    return True
                return False
        return False

    def return_book(self, title):
        for book in self.books:
            if book.title == title:
                book.copies += 1
                return True
        return False

    def total_copies(self):
        return sum(book.copies for book in self.books)

    def available_titles(self):
        return sorted(book.title for book in self.books if book.copies > 0)
""",
        hints=[
            "先写 Book，再写 Library；Library 用一个列表保存 Book，借书、还书时先按 title 找到对应的 Book 对象，再修改它的 copies。",
            "查找可以写循环，找到第一本同名书后立即处理并 return；添加前先检查是否已有同名书；书名列表用 sorted 处理。",
            "检查所有方法在找不到书时返回 False；copies 为 0 时不要再减；available_titles 只包含 copies > 0 的书并排好序；不要忘记 __str__ 返回字符串。",
        ],
        tests=[
            a(
                "基础馆藏",
                """
                lib = Library()
                alpha = Book("Alpha", "Ann", 2)
                beta = Book("Beta", "Bob")
                assert lib.add_book(alpha) is True
                assert lib.add_book(beta) is True
                assert [book.title for book in lib.books] == ["Alpha", "Beta"]
                assert lib.total_copies() == 3
                assert lib.available_titles() == ["Alpha", "Beta"]
                assert str(alpha) == "《Alpha》Ann（2本）"
                """,
            ),
            a(
                "借书与还书",
                """
                lib = Library()
                book = Book("Gamma", "Gil")
                assert lib.add_book(book) is True
                assert lib.borrow("Gamma") is True
                assert book.copies == 0
                assert lib.borrow("Gamma") is False
                assert lib.total_copies() == 0
                assert lib.available_titles() == []
                assert lib.return_book("Gamma") is True
                assert book.copies == 1
                assert lib.available_titles() == ["Gamma"]
                """,
            ),
            a(
                "重名与不存在的书",
                """
                lib = Library()
                assert lib.add_book(Book("Delta", "Dan")) is True
                assert lib.add_book(Book("Delta", "Other", 5)) is False
                assert lib.total_copies() == 1
                assert lib.borrow("Nope") is False
                assert lib.return_book("Nope") is False
                """,
            ),
            a(
                "排序与可借状态",
                """
                lib = Library()
                lib.add_book(Book("Zeta", "Zed", 1))
                lib.add_book(Book("Alpha", "Ann", 2))
                lib.add_book(Book("Mu", "Max", 1))
                assert lib.available_titles() == ["Alpha", "Mu", "Zeta"]
                assert lib.borrow("Alpha") is True
                assert lib.borrow("Alpha") is True
                assert lib.available_titles() == ["Mu", "Zeta"]
                """,
            ),
            a(
                "默认本数与字符串",
                """
                book = Book("Epsilon", "Eve")
                assert book.copies == 1
                assert str(book) == "《Epsilon》Eve（1本）"
                """,
            ),
        ],
    ),
]
