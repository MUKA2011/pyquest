"""Chapter 7 — 字典集市 · 字典与集合 (10 levels).

Authored as Python strings so Markdown and code blocks are easy to edit;
tools/build_content.py turns this into data/levels.json.
"""

from content._common import L, t

LEVELS = [
    L(
        7, 1,
        "字典的取货窗口",
        "创建字典，用 get() 按键取值并提供默认值",
        2,
        ["字典", "get()", "默认值"],
        lesson=r"""
        ## 用键查值

        字典用花括号 `{}` 保存“键: 值”对，键通常是字符串，值可以是任意类型：

        ```python
        stock = {"ink": 4, "paper": 9}
        print(stock["ink"])          # 4
        print(stock.get("pen"))      # None
        print(stock.get("pen", 0))   # 0
        ```

        - 用 `字典[键]` 取值，键不存在时会报 `KeyError`。
        - `字典.get(键, 默认值)` 在键不存在时返回默认值，不会报错；不写默认值时返回 `None`。
        - 每个键只能出现一次，但值可以重复。
        """,
        task=r"""
        请先在代码里创建这个字典：

        ```python
        ages = {"Mia": 12, "Leo": 15, "Zoe": 9}
        ```

        然后读入一个名字，用 `get()` 查询年龄，输出一行：

        ```text
        年龄：<年龄或“未知”>
        ```

        如果名字不在字典中，输出 `年龄：未知`。例如输入 `Leo`，应输出：

        ```text
        年龄：15
        ```

        不要给 `input()` 加提示语。
        """,
        solution="""
        ages = {"Mia": 12, "Leo": 15, "Zoe": 9}
        name = input()
        print(f"年龄：{ages.get(name, '未知')}")
        """,
        hints=[
            '先用花括号创建题目给出的 `ages` 字典；读入名字后，用 `get()` 按键查询。',
            '`ages.get(name, "未知")` 会在找不到时返回“未知”，找到时返回对应年龄。',
            '输出只有一行，标签是“年龄：”；`get()` 的两个参数用逗号分隔，默认值“未知”要加引号；不要给 `input()` 加提示语。',
        ],
        tests=[
            t("Leo", "年龄：15", input="Leo\n"),
            t("Mia", "年龄：12", input="Mia\n"),
            t("Zoe", "年龄：9", input="Zoe\n"),
            t("不存在的名字", "年龄：未知", input="Ada\n"),
        ],
        needs_input=True,
    ),
    L(
        7, 2,
        "库存增删改",
        "用下标赋值增加或修改条目，用 del 删除条目",
        2,
        ["字典赋值", "del", "排序输出"],
        lesson=r"""
        ## 给字典加一项、改一项、删一项

        字典可以随时增加、修改和删除条目：

        ```python
        stock = {"pen": 5, "book": 2}
        stock["pen"] = 8        # 键已存在：修改
        stock["bag"] = 4        # 键不存在：新增
        del stock["book"]       # 删除指定键
        print(stock["pen"])     # 8
        ```

        - `字典[键] = 值` 既能新增也能修改，取决于键是否已经存在。
        - `del 字典[键]` 删除整个键值对；也可以用 `字典.pop(键)` 删除并取出值。
        - 删除不存在的键会报 `KeyError`，所以要确保删除的键存在。
        - 需要按固定顺序输出字典时，可以用 `for key in sorted(字典):` 按排好序的键遍历。
        """,
        task=r"""
        已有库存字典：

        ```python
        books = {"art": 2, "math": 1, "python": 3}
        ```

        请读入三行：

        1. 一个书名
        2. 这个书名的新数量（整数）
        3. 要删除的书名（保证在字典中存在，且与第一行不同）

        把“书名 → 数量”写入字典（如果书名已存在就更新数量，否则新增），再删除第三行的书名。最后先输出一行 `已删除：<书名>`，再按书名字母顺序输出剩余的每一本书，格式为：

        ```text
        已删除：<书名>
        <书名>: <数量>
        ...
        ```

        例如输入：

        ```text
        music
        4
        math
        ```

        应输出：

        ```text
        已删除：math
        art: 2
        music: 4
        python: 3
        ```

        不要给 `input()` 加提示语。
        """,
        solution="""
        books = {"art": 2, "math": 1, "python": 3}
        name = input()
        count = int(input())
        remove_name = input()
        books[name] = count
        del books[remove_name]
        print(f"已删除：{remove_name}")
        for book in sorted(books):
            print(f"{book}: {books[book]}")
        """,
        hints=[
            '先把三行读进来；用 `字典[键] = 值` 新增或更新，再用 `del 字典[键]` 删除。',
            '读取数量时用 `int(input())`；删除后遍历排序后的键：`for book in sorted(books):`，并输出 `书名: 数量`。',
            '输出顺序：先“已删除：<书名>”，再按书名字母顺序逐行输出；删除行是中文冒号，库存行是英文冒号加一个空格；如果书名已存在，赋值会覆盖旧数量而不是新增一项。',
        ],
        tests=[
            t("music 4 删除 math", "已删除：math\nart: 2\nmusic: 4\npython: 3", input="music\n4\nmath\n"),
            t("更新 python 删除 art", "已删除：art\nmath: 1\npython: 6", input="python\n6\nart\n"),
            t("更新 art 删除 math", "已删除：math\nart: 9\npython: 3", input="art\n9\nmath\n"),
            t("新增 music 删除 python", "已删除：python\nart: 2\nmath: 1\nmusic: 0", input="music\n0\npython\n"),
        ],
        needs_input=True,
    ),
    L(
        7, 3,
        "逐项清点",
        "用 items() 遍历字典，统计总价",
        2,
        ["items()", "遍历字典", "累加"],
        lesson=r"""
        ## 把字典里的键和值一起取出来

        `items()` 可以一次取出字典中的“键”和“值”：

        ```python
        supply = {"rope": 6, "tape": 2}
        for name, amount in supply.items():
            print(name, amount)
        ```

        - `字典.items()` 返回一组组“键, 值”对，可以用两个变量同时接住。
        - 遍历时不要增加或删除字典的键；做汇总时在循环里累加即可。
        - 字典会保留键的插入顺序；需要固定输出时，可以在任务里规定按输入顺序或先排序。
        """,
        task=r"""
        请读入商品价格表：

        - 第一行：商品数量 n（0 ≤ n ≤ 50）
        - 接下来 n 行：每行是商品名和一个整数价格，用空格分隔；商品名不重复，且不含空格。

        输出：
        先按输入顺序逐行输出“<商品>：<价格> 元”，最后一行输出“总计：<总价> 元”。

        例如输入：

        ```text
        3
        pen 3
        book 12
        bag 25
        ```

        应输出：

        ```text
        pen：3 元
        book：12 元
        bag：25 元
        总计：40 元
        ```

        不要给 `input()` 加提示语。
        """,
        solution="""
        n = int(input())
        prices = {}
        for _ in range(n):
            name, price_text = input().split()
            prices[name] = int(price_text)
        total = 0
        for name, price in prices.items():
            print(f"{name}：{price} 元")
            total += price
        print(f"总计：{total} 元")
        """,
        hints=[
            '先读入 n，然后循环 n 次，把每行的商品名和价格存入字典。',
            '用 `prices[name] = int(price_text)` 建立映射；再遍历 `prices.items()`，用 `name, price` 同时接收键和值，并在循环里累加总价。',
            '输出按输入顺序（字典会保留插入顺序）；每行是“商品：价格 元”，最后输出“总计：<总价> 元”；注意 n 可以是 0，此时循环一次也不执行。',
        ],
        tests=[
            t("三种商品", "pen：3 元\nbook：12 元\nbag：25 元\n总计：40 元", input="3\npen 3\nbook 12\nbag 25\n"),
            t("没有商品", "总计：0 元", input="0\n"),
            t("一种商品", "tea：8 元\n总计：8 元", input="1\ntea 8\n"),
            t("四种商品", "apple：5 元\npear：6 元\nplum：7 元\nfig：8 元\n总计：26 元", input="4\napple 5\npear 6\nplum 7\nfig 8\n"),
        ],
        needs_input=True,
    ),
    L(
        7, 4,
        "词频统计员",
        "用字典记录每个单词出现的次数，并按字母顺序输出",
        2,
        ["词频", "get()", "sorted()"],
        lesson=r"""
        ## 用字典来计数

        要把一堆东西各出现多少次记下来，可以把“东西”作为键、“次数”作为值，每遇到一次就给计数加 1：

        ```python
        tally = {"red": 1}
        tally["red"] = tally.get("red", 0) + 1
        tally["blue"] = tally.get("blue", 0) + 1
        print(tally["red"])   # 2
        ```

        - `字典.get(键, 0)` 在没有记录时返回 `0`，所以这一行可以同时处理“第一次出现”和“再次出现”。
        - 统计完成后，可以用 `sorted(字典)` 按键排序，再遍历输出。
        - 遍历字典的键时不要直接增加或删除键。
        """,
        task=r"""
        请读入一行由小写英文单词组成的句子（单词之间用单个空格分隔，至少 1 个单词）。统计每个单词出现的次数，并按单词的字母顺序输出，每行一个：

        ```text
        <单词>: <次数>
        ```

        例如输入 `kiwi pear kiwi apple`，应输出：

        ```text
        apple: 1
        kiwi: 2
        pear: 1
        ```

        注意统计行使用英文冒号，冒号后有一个空格；不要给 `input()` 加提示语。
        """,
        solution="""
        sentence = input()
        counts = {}
        for word in sentence.split():
            counts[word] = counts.get(word, 0) + 1
        for word in sorted(counts):
            print(f"{word}: {counts[word]}")
        """,
        hints=[
            '先建一个空字典，再逐个取出句子中的单词进行计数。',
            '遇到单词 `w` 时写 `counts[w] = counts.get(w, 0) + 1`；全部统计完后，用 `sorted(counts)` 按字母顺序遍历。',
            '输出格式是 `单词: 次数`，冒号后用空格；按单词字母顺序输出；`input().split()` 会按空白拆分。',
        ],
        tests=[
            t("样例词频", "apple: 1\nkiwi: 2\npear: 1", input="kiwi pear kiwi apple\n"),
            t("单词出现多次", "bird: 1\ncat: 2\ndog: 3", input="dog cat dog bird cat dog\n"),
            t("只有一个单词", "moon: 1", input="moon\n"),
            t("并列次数", "a: 2\nb: 2", input="b a b a\n"),
        ],
        needs_input=True,
    ),
    L(
        7, 5,
        "集合去重站",
        "用 set() 去重，再把结果排序输出",
        2,
        ["set", "去重", "sorted()"],
        lesson=r"""
        ## 集合：只留一份

        `set()` 可以把一列数据变成集合，重复的元素会自动去掉：

        ```python
        votes = ["tea", "coffee", "tea", "juice"]
        unique = set(votes)
        print(len(unique))   # 3
        ```

        - 集合里的元素不重复；`len(集合)` 给出元素个数。
        - 集合**不保证顺序**，所以需要固定输出时，先用 `sorted(集合)` 变成排好序的列表。
        - 集合用花括号表示，例如 `{1, 2, 3}`；空集合要写 `set()`，不能写 `{}`（那是空字典）。
        """,
        task=r"""
        请读入一行整数（用空格分隔，至少 1 个）。输出两行：

        ```text
        去重结果：<从小到大排序后的不重复数字列表>
        不同数字个数：<不重复数字的个数>
        ```

        例如输入 `3 1 3 2 1`，应输出：

        ```text
        去重结果：[1, 2, 3]
        不同数字个数：3
        ```

        不要给 `input()` 加提示语。
        """,
        solution="""
        nums = [int(x) for x in input().split()]
        unique = sorted(set(nums))
        print(f"去重结果：{unique}")
        print(f"不同数字个数：{len(unique)}")
        """,
        hints=[
            '先用列表推导式把输入的字符串转成整数列表，再用 `set()` 去重。',
            '`set(nums)` 得到不重复元素；集合本身没有固定顺序，用 `sorted(set(nums))` 得到从小到大排序的列表。',
            '输出顺序是“去重结果”（列表）在前、“不同数字个数”在后；数字按数值排序，不是按字符串排序；`input()` 不要加提示语。',
        ],
        tests=[
            t("样例去重", "去重结果：[1, 2, 3]\n不同数字个数：3", input="3 1 3 2 1\n"),
            t("全部相同", "去重结果：[5]\n不同数字个数：1", input="5 5 5\n"),
            t("按数值排序", "去重结果：[1, 2, 10]\n不同数字个数：3", input="10 2 10 1\n"),
            t("包含负数", "去重结果：[-1, 0, 2]\n不同数字个数：3", input="-1 0 -1 2 0\n"),
        ],
        needs_input=True,
    ),
    L(
        7, 6,
        "集合的交并差",
        "对两组数字做交集、并集和差集运算",
        2,
        ["交集", "并集", "差集"],
        lesson=r"""
        ## 集合之间的运算

        两个集合可以做交集、并集和差集运算：

        ```python
        left = {6, 9, 12}
        right = {9, 15}
        print(left & right)          # {9}
        print(sorted(left | right))  # [6, 9, 12, 15]
        print(sorted(left - right))  # [6, 12]
        ```

        - `&` 交集：两边都有的元素。
        - `|` 并集：两边合起来的元素（重复只算一次）。
        - `-` 差集：左边有、右边没有的元素。
        - 集合运算的结果仍然是集合，输出顺序不固定；需要固定顺序时用 `sorted()` 转成列表。
        """,
        task=r"""
        请读入两行，每行是一组整数（用单个空格分隔，每组至少 1 个数字）。分别输出三行：

        ```text
        交集：<两组都有的数字，排序后的列表>
        并集：<两组中所有数字，排序后的列表>
        差集：<第一组有、第二组没有的数字，排序后的列表>
        ```

        结果都写成从小到大排序的列表。例如输入：

        ```text
        1 2 3 4
        3 4 5
        ```

        应输出：

        ```text
        交集：[3, 4]
        并集：[1, 2, 3, 4, 5]
        差集：[1, 2]
        ```

        不要给 `input()` 加提示语。
        """,
        solution="""
        first = set([int(x) for x in input().split()])
        second = set([int(x) for x in input().split()])
        print(f"交集：{sorted(first & second)}")
        print(f"并集：{sorted(first | second)}")
        print(f"差集：{sorted(first - second)}")
        """,
        hints=[
            '先把两行分别转成整数列表，再变成集合；集合会自动去掉重复数字。',
            '交集用 `&`，并集用 `|`，差集用 `-`；结果都是集合，要用 `sorted()` 转成从小到大排序的列表。',
            '输出顺序是交集、并集、差集；差集是第一组减去第二组；每行格式为“标签：[列表]”；输入可能有重复数字。',
        ],
        tests=[
            t("样例交并差", "交集：[3, 4]\n并集：[1, 2, 3, 4, 5]\n差集：[1, 2]", input="1 2 3 4\n3 4 5\n"),
            t("输入有重复数字", "交集：[1]\n并集：[1, 2, 3, 5]\n差集：[5]", input="5 1 5\n2 1 3\n"),
            t("按数值排序", "交集：[2]\n并集：[2, 3, 4, 10]\n差集：[4, 10]", input="10 2 4\n2 3\n"),
            t("没有交集", "交集：[]\n并集：[1, 2, 3, 4]\n差集：[1, 2]", input="1 2\n3 4\n"),
        ],
        needs_input=True,
    ),
    L(
        7, 7,
        "字符频率表",
        "统计字符串中每个字符出现的次数并排序输出",
        2,
        ["字符频次", "字典", "遍历字符串"],
        lesson=r"""
        ## 一个字符一个字符地数

        字符串可以直接用 `for` 遍历，每次取出一个字符：

        ```python
        letters = "cacao"
        for ch in letters:
            print(ch)
        ```

        - 字符和单词一样，也可以作为字典的键；计数时可以用 `frequency[ch] = frequency.get(ch, 0) + 1`。
        - 如果只想统计某些字符，可以在循环里加 `if` 条件。
        - 字典的键没有固定输出顺序，需要按字符顺序输出时先排序键：`sorted(frequency)`。
        """,
        task=r"""
        请读入一行只包含小写英文字母的文本（至少 1 个字母）。统计每个字符出现的次数，并按字符的字母顺序输出，每行格式为：

        ```text
        <字符>: <次数>
        ```

        例如输入 `banana`，应输出：

        ```text
        a: 3
        b: 1
        n: 2
        ```

        注意统计行使用英文冒号，冒号后有一个空格；不要给 `input()` 加提示语。
        """,
        solution="""
        text = input()
        counts = {}
        for ch in text:
            counts[ch] = counts.get(ch, 0) + 1
        for ch in sorted(counts):
            print(f"{ch}: {counts[ch]}")
        """,
        hints=[
            '用一个空字典记录每个字符的次数，遍历字符串中的每一个字符。',
            '对每个字符 `ch` 写 `counts[ch] = counts.get(ch, 0) + 1`；统计完成后用 `sorted(counts)` 按字母顺序遍历输出。',
            '输出格式是 `字符: 次数`，冒号后有空格；每个出现过的字符输出一行；输入只有小写字母；`input()` 不要加提示语。',
        ],
        tests=[
            t("banana", "a: 3\nb: 1\nn: 2", input="banana\n"),
            t("mississippi", "i: 4\nm: 1\np: 2\ns: 4", input="mississippi\n"),
            t("单个字符", "a: 1", input="a\n"),
            t("abracadabra", "a: 5\nb: 2\nc: 1\nd: 1\nr: 2", input="abracadabra\n"),
        ],
        needs_input=True,
    ),
    L(
        7, 8,
        "成员档案卡",
        "用“列表套字典”保存多名成员，并汇总积分",
        2,
        ["列表嵌套字典", "字段访问", "累加"],
        lesson=r"""
        ## 列表里放字典

        把多个“带字段”的记录放进列表，就是“列表套字典”：

        ```python
        pets = [
            {"kind": "cat", "age": 2},
            {"kind": "dog", "age": 5},
        ]
        for pet in pets:
            print(pet["kind"], pet["age"])
        ```

        - 每个字典是一张“记录卡”，用键取字段：`pet["kind"]`。
        - 外层列表保存多条记录，遍历时每次取到一张记录卡。
        - 创建这种结构时，可以先建空列表，再用 `append()` 逐个加入字典。
        """,
        task=r"""
        请读入成员名单：

        - 第一行：成员人数 n（1 ≤ n ≤ 50）
        - 接下来 n 行：每行是姓名和积分，用单个空格分隔；姓名不含空格，积分是整数。

        请把每位成员保存为“列表里套字典”的结构，例如一位成员可以写成 `{"name": "小满", "points": 92}`。然后按输入顺序输出：

        ```text
        <姓名>：<积分> 分
        ...
        总积分：<所有积分之和>
        ```

        例如输入：

        ```text
        3
        小满 92
        阿星 58
        Lina 76
        ```

        应输出：

        ```text
        小满：92 分
        阿星：58 分
        Lina：76 分
        总积分：226
        ```

        不要给 `input()` 加提示语。
        """,
        solution="""
        n = int(input())
        members = []
        for _ in range(n):
            name, points_text = input().split()
            members.append({"name": name, "points": int(points_text)})
        total = 0
        for member in members:
            name = member["name"]
            points = member["points"]
            print(f"{name}：{points} 分")
            total += points
        print(f"总积分：{total}")
        """,
        hints=[
            '先读入 n，建一个空列表；循环 n 次，每次读入一行并拆成姓名和积分。',
            '每次循环用 `members.append({"name": name, "points": int(points_text)})` 加入一张记录卡；之后再遍历列表，用 `member["name"]` 和 `member["points"]` 取出字段。',
            '先按输入顺序输出每位成员，格式是“姓名：积分 分”；最后输出“总积分：<总和>”；不要忘记把积分转成整数。',
        ],
        tests=[
            t("三名成员", "小满：92 分\n阿星：58 分\nLina：76 分\n总积分：226", input="3\n小满 92\n阿星 58\nLina 76\n"),
            t("两名成员", "Ada：100 分\nBob：0 分\n总积分：100", input="2\nAda 100\nBob 0\n"),
            t("一名成员", "Milo：88 分\n总积分：88", input="1\nMilo 88\n"),
            t("四名成员", "小明：10 分\n小刚：20 分\n小雨：30 分\n小风：40 分\n总积分：100", input="4\n小明 10\n小刚 20\n小雨 30\n小风 40\n"),
        ],
        needs_input=True,
    ),
    L(
        7, 9,
        "推导式工坊",
        "用字典推导式和集合推导式生成平方字典与平方集合",
        2,
        ["字典推导式", "集合推导式"],
        lesson=r"""
        ## 字典推导式与集合推导式

        推导式不只可以生成列表，也可以生成字典和集合：

        ```python
        cities = ["oslo", "lima", "oslo"]
        name_lengths = {city: len(city) for city in cities}
        initials = {city[0] for city in cities}
        print(name_lengths)     # {'oslo': 4, 'lima': 4}
        print(sorted(initials)) # ['l', 'o']
        ```

        - 字典推导式：`{键表达式: 值表达式 for 变量 in 序列}`。
        - 集合推导式：`{表达式 for 变量 in 序列}`，重复结果会自动去掉。
        - 两种推导式都可以加 `if` 条件；需要固定顺序时，可以先用 `sorted()` 遍历源数据，或把结果排序后再输出。
        """,
        task=r"""
        请读入一行整数（用空格分隔，至少 1 个，可能有重复），输出两行：

        ```text
        平方字典：<数字到平方的字典，按键从小到大>
        不同平方值：<所有平方值去重后从小到大排序的列表>
        ```

        例如输入 `3 1 2`，应输出：

        ```text
        平方字典：{1: 1, 2: 4, 3: 9}
        不同平方值：[1, 4, 9]
        ```

        请使用字典推导式和集合推导式；字典的键要按数字从小到大输出；不要给 `input()` 加提示语。
        """,
        solution="""
        nums = [int(x) for x in input().split()]
        square_map = {x: x * x for x in sorted(nums)}
        square_set = sorted({x * x for x in nums})
        print(f"平方字典：{square_map}")
        print(f"不同平方值：{square_set}")
        """,
        hints=[
            '先得到整数列表；字典推导式写成 `{x: x * x for x in ...}`，集合推导式写成 `{x * x for x in ...}`。',
            '字典要按键从小到大：在字典推导式里遍历 `sorted(nums)`；集合会自动去掉重复平方值，最后用 `sorted()` 转成列表。',
            '输出顺序是“平方字典”在前、“不同平方值”在后；输入重复时，平方相同的不同数字在字典里是不同键，但集合里只保留一个平方值；`input()` 不要加提示语。',
        ],
        tests=[
            t("样例平方", "平方字典：{1: 1, 2: 4, 3: 9}\n不同平方值：[1, 4, 9]", input="3 1 2\n"),
            t("相反数平方相同", "平方字典：{-2: 4, 2: 4, 3: 9}\n不同平方值：[4, 9]", input="-2 2 3\n"),
            t("输入有重复", "平方字典：{1: 1, 5: 25}\n不同平方值：[1, 25]", input="5 5 1\n"),
            t("包含零和负数", "平方字典：{-1: 1, 0: 0}\n不同平方值：[0, 1]", input="0 -1\n"),
        ],
        needs_input=True,
    ),
    L(
        7, 10,
        "投票大挑战",
        "统计投票、按票数排名并找出获胜者",
        3,
        ["字典", "排序", "综合挑战"],
        lesson=r"""
        ## 综合挑战：把结构组合起来

        投票统计通常用字典记录“名字 → 票数”。要给候选人排名，可以把字典转成列表再排序。列表里的元组会按从左到右的顺序比较：

        ```python
        scores = [(3, "b"), (3, "a"), (1, "c")]
        scores.sort()
        print(scores)   # [(1, 'c'), (3, 'a'), (3, 'b')]
        ```

        - 第一项相同时，会比较第二项；所以把“票数”放在前面就能先按票数排序。
        - `sort()` 默认从小到大；要让多的排前面，可以用负数或 `reverse=True`。
        - 统计时可以用字典的 `get(名字, 0) + 1` 处理第一次出现的名字。
        """,
        task=r"""
        请读入投票记录：

        - 第一行：投票人数 n（1 ≤ n ≤ 100）
        - 接下来 n 行：每行一个候选人名字（只包含小写英文字母，不含空格）

        统计每位候选人的得票数，输出：

        ```text
        得票统计：
        <候选人>: <票数>
        ...
        获胜者：<候选人>
        ```

        得票统计按票数从高到低排列；票数相同时按候选人名字的字母顺序排列。获胜者是排名第一的候选人。例如输入：

        ```text
        5
        alice
        bob
        alice
        carol
        alice
        ```

        应输出：

        ```text
        得票统计：
        alice: 3
        bob: 1
        carol: 1
        获胜者：alice
        ```

        不要给 `input()` 加提示语。
        """,
        solution="""
        n = int(input())
        tally = {}
        for _ in range(n):
            name = input()
            tally[name] = tally.get(name, 0) + 1
        ranking = [(-count, name) for name, count in tally.items()]
        ranking.sort()
        print("得票统计：")
        for negative_count, name in ranking:
            print(f"{name}: {-negative_count}")
        print(f"获胜者：{ranking[0][1]}")
        """,
        hints=[
            '用字典统计每个人的票数：每读入一个名字，就把它的计数加 1。',
            '把每个候选人和票数变成 `(-票数, 名字)` 的元组放进列表，再用 `sort()`；这样票数多的在前，票数相同按名字字母顺序排列。',
            '先输出“得票统计：”，再按排序结果逐行输出“名字: 票数”；获胜者是排好序后第一个元组的名字；最后输出“获胜者：<名字>”；注意统计行用英文冒号，获胜者行用中文冒号。',
        ],
        tests=[
            t("样例投票", "得票统计：\nalice: 3\nbob: 1\ncarol: 1\n获胜者：alice", input="5\nalice\nbob\nalice\ncarol\nalice\n"),
            t("票数并列按名字排序", "得票统计：\nalice: 2\nbob: 2\n获胜者：alice", input="4\nbob\nalice\nbob\nalice\n"),
            t("只有一票", "得票统计：\nzoe: 1\n获胜者：zoe", input="1\nzoe\n"),
            t("三人竞争", "得票统计：\ndan: 3\neve: 2\nfrank: 1\n获胜者：dan", input="6\ndan\neve\ndan\nfrank\neve\ndan\n"),
        ],
        needs_input=True,
    ),
]
